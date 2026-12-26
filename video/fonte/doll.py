"""Jointed puppets cut from the original drawing. Angles: 0 hangs down, + swings to the right, degrees."""
import cv2,numpy as np,functools
from lib import smooth,ss,C,S,W,H
import r2
cache=functools.lru_cache(None)
def cut(src,poly,sm=2,feather=1.0,flip=False,js=()):
    p=smooth(np.array(poly,'f4'),sm) if sm else np.array(poly,'f4');x0,y0=np.floor(p.min(0)).astype(int)-6;x1,y1=np.ceil(p.max(0)).astype(int)+6;x0,y0=max(0,x0),max(0,y0);x1,y1=min(src.shape[1],x1),min(src.shape[0],y1)
    m=np.zeros((y1-y0,x1-x0),'u1');cv2.fillPoly(m,[np.round((p-(x0,y0))*16).astype('i4')],255,cv2.LINE_AA,4);m=cv2.GaussianBlur(m,(0,0),feather).astype('f4')[...,None]/255
    im=(src[y0:y1,x0:x1]*m).astype('f4');J=[np.array(j,'f4')-(x0,y0) for j in js]
    if flip:im=np.ascontiguousarray(im[:,::-1]);J=[np.array([im.shape[1]-1-j[0],j[1]],'f4') for j in J]
    return im,J
def solid(src):          # premultiplied, opaque inside the figure
    return src.copy()
@cache
def kit(k):
    A=r2.fp.copy();D={}
    if k=='D':
        # trousers behind the fist: continue the cloth from beside it
        P=A.copy();P[1205:1345,768:872]=P[1205:1345,872:976][:,::-1];P[1205:1262,768:1030]=P[1262:1319,768:1030][::-1]
        D['torso']=cut(A,[(712,812),(735,780),(775,752),(815,768),(845,762),(870,800),(930,800),(935,778),(975,788),(1012,850),(1004,900),(1006,1000),(1008,1120),(1006,1262),(920,1264),(834,1262),(826,1180),(806,1050),(790,940),(775,870),(728,850)],1,1,js=[(920,1270),(778,888),(990,888),(900,790)])
        D['pelvis']=cut(P,[(776,1225),(1022,1225),(1026,1330),(1000,1390),(940,1370),(912,1345),(880,1390),(800,1400),(768,1330)],1,1,js=[(920,1270),(838,1315),(972,1315)])
        leg=lambda t,s,f,js,fl=False:(cut(P,t,2,1,fl,js[:2]),cut(P,s,2,1,fl,js[1:3]),cut(P,f,1,1,fl,js[2:]))
        D['legL']=leg([(770,1262),(890,1262),(912,1340),(885,1450),(868,1540),(850,1600),(800,1622),(752,1600),(742,1500),(752,1400)],[(750,1500),(870,1500),(862,1570),(846,1680),(850,1790),(842,1822),(738,1822),(728,1750),(742,1640)],[(735,1782),(848,1782),(860,1840),(925,1870),(936,1916),(720,1916),(722,1880),(735,1850)],[(838,1310),(808,1555),(792,1795)])
        D['legR']=leg([(935,1262),(1022,1262),(1030,1340),(1068,1480),(1050,1590),(1005,1625),(962,1600),(946,1500),(915,1350)],[(944,1500),(1062,1500),(1050,1580),(1066,1690),(1086,1780),(1070,1812),(1000,1812),(984,1740),(966,1620)],[(1000,1785),(1050,1762),(1084,1768),(1130,1800),(1216,1840),(1216,1884),(998,1884)],[(972,1310),(1004,1555),(1040,1788)])
        D['side']=D['legR']
        D['head']=cut(A,[(730,470),(1070,470),(1062,700),(1052,745),(1000,768),(962,764),(940,776),(905,796),(872,784),(846,762),(820,756),(790,745),(735,712)],0,.8,js=[(900,790)])
        D['org']=(730-6,470-6)
    else:
        P=A.copy();P[1040:1092,300:560]=P[1092:1144,300:560][::-1]                      # hand out of the pocket
        T=A.copy();s=T[925:958,425:566].copy()
        for i,y in enumerate(range(958,1066,33)):h=min(33,1066-y);T[y:y+h,425:566]=(s[::-1] if i%2==0 else s)[:h]
        T[925:1066,425:566]=np.where(T[925:1066,425:566,3:]>.0,T[925:1066,425:566],0);sl=T[900:1066,480:570];kk=(sl[...,3:]<.9);col=np.median(A[930:950,500:540].reshape(-1,4),0);T[850:1066,540:575]=T[850:1066,540:575]*A[850:1066,540:575,3:]*0+col
        z=A[955:1050,410:450].copy();lum=z[...,:3].mean(2,keepdims=True);keep=cv2.GaussianBlur((lum>.42).astype('f4'),(0,0),1)[...,None]*(np.arange(955,1050)<1036)[:,None,None];T[955:1050,410:450]=T[955:1050,410:450]*(1-keep)+z*keep
        D['torso']=cut(T,[(362,682),(385,664),(425,652),(452,662),(492,640),(505,628),(570,610),(600,640),(612,684),(590,720),(566,790),(560,900),(562,1000),(560,1062),(430,1064),(306,1060),(300,990),(322,925),(336,850),(342,760),(352,720)],1,1,js=[(432,1080),(368,752),(560,742),(452,664)])
        D['pelvis']=cut(P,[(302,1045),(556,1045),(560,1150),(545,1230),(470,1215),(424,1182),(400,1220),(310,1230),(302,1150)],1,1,js=[(432,1080),(362,1130),(495,1130)])
        leg=lambda t,s,f,js,fl=False:(cut(P,t,2,1,fl,js[:2]),cut(P,s,2,1,fl,js[1:3]),cut(P,f,1,1,fl,js[2:]))
        D['legL']=leg([(300,1085),(420,1085),(424,1190),(412,1300),(410,1450),(404,1510),(368,1530),(326,1510),(320,1420),(300,1250)],[(320,1420),(412,1420),(426,1540),(402,1660),(400,1760),(380,1806),(318,1800),(286,1776),(312,1700),(330,1580)],[(280,1765),(330,1772),(384,1790),(384,1868),(166,1860),(166,1830),(200,1800)],[(362,1130),(368,1470),(345,1782)])
        D['legR']=leg([(425,1085),(558,1085),(562,1250),(582,1420),(580,1490),(545,1515),(504,1500),(480,1410),(440,1250),(424,1180)],[(490,1400),(582,1410),(612,1560),(618,1700),(620,1790),(600,1818),(536,1818),(530,1740),(520,1600),(500,1500)],[(535,1790),(612,1790),(622,1840),(632,1916),(488,1916),(498,1862),(530,1835)],[(495,1130),(540,1455),(576,1800)])
        D['side']=leg([(300,1085),(420,1085),(424,1190),(412,1300),(410,1450),(404,1510),(368,1530),(326,1510),(320,1420),(300,1250)],[(320,1420),(412,1420),(426,1540),(402,1660),(400,1760),(380,1806),(318,1800),(286,1776),(312,1700),(330,1580)],[(280,1765),(330,1772),(384,1790),(384,1868),(166,1860),(166,1830),(200,1800)],[(362,1130),(368,1470),(345,1782)],True)
        D['head']=cut(A,[(250,380),(610,380),(600,560),(560,604),(512,622),(494,648),(470,668),(440,660),(396,644),(345,606),(260,600)],0,.8,js=[(452,664)])
        D['org']=(250-6,380-6)
    # both boys wear the same navy hoodie sleeve; Mateus gets bare wrists
    Q=r2.fp.copy()
    if k=='M':
        r=Q[1195:1312,745:865];l=r[...,:3].mean(2);sat=(r[...,2]-r[...,0]);band=cv2.GaussianBlur(((l>.36)).astype('f4'),(0,0),2.2)[...,None]
        sk=C(.56,.60,.80);sh=np.clip(cv2.GaussianBlur(l,(0,0),2)/.62,.62,1.08)[...,None];r[...,:3]=r[...,:3]*(1-band)+sk*sh*r[...,3:]*band
    D['up']=cut(Q,[(752,832),(800,836),(826,890),(822,980),(822,1060),(800,1112),(762,1122),(716,1104),(698,1050),(702,1000),(722,930),(724,870)],2,1,js=[(774,882),(762,1056)])
    D['fo']=cut(Q,[(722,1010),(760,996),(804,1008),(826,1060),(830,1130),(830,1200),(846,1240),(860,1302),(815,1312),(770,1304),(764,1272),(764,1236),(745,1200),(708,1150),(700,1080)],2,1,js=[(762,1056),(806,1280)])
    return D
def T_(x,y):return np.float32([[1,0,x],[0,1,y],[0,0,1]])
def R_(d,sx=1.,sy=1.):a=np.deg2rad(d);c,s=np.cos(a),np.sin(a);return np.array([[c*sx,s*sy,0],[-s*sx,c*sy,0],[0,0,1]],'f4')   # + turns a hanging limb to the right
def blit(cv,im,M,dim=1.):
    h,w=im.shape[:2];q=(M@np.array([[0,w,0,w],[0,0,h,h],[1,1,1,1]],'f4'))[:2];x0,y0=np.maximum(np.floor(q.min(1)).astype(int)-1,0);x1,y1=np.minimum(np.ceil(q.max(1)).astype(int)+2,(cv.shape[1],cv.shape[0]))
    if x1<=x0 or y1<=y0:return
    m=(T_(-x0,-y0)@M)[:2];z=np.hypot(M[0,0],M[1,0])
    if z<.55:im=cv2.GaussianBlur(im,(0,0),.32/z)
    r=np.clip(cv2.warpAffine(im,m,(int(x1-x0),int(y1-y0)),flags=cv2.INTER_LINEAR),0,1);d=cv[y0:y1,x0:x1];d*=1-r[...,3:]
    if dim!=1.:r[...,:3]*=dim
    d+=r
hw={}
def head(k,t,gust,bl,talk,turn,nod):
    im,_=kit(k)['head'];ox,oy=kit(k)['org'];h,w=im.shape[:2]
    if k not in hw:
        hh=(r2.h1 if k=='M' else r2.h2)[oy:oy+h,ox:ox+w].astype('f4');yy,xx=np.mgrid[oy:oy+h,ox:ox+w].astype('f4');f=(432,585) if k=='M' else (897,712);hw[k]=(hh,xx,yy,np.exp(-((xx-f[0])/85)**2-((yy-f[1])/95)**2))
    hh,xx,yy,fw=hw[k]
    if bl>0 or talk>.02:
        a=im[...,3:].copy();full=TMP(k);full[oy:oy+h,ox:ox+w]=r2.fp[oy:oy+h,ox:ox+w]
        if bl>0:r2.closed(full,bl,0 if k=='M' else 1)
        if talk>.02:
            mx,my,mw,an=(441,615,14,-13) if k=='M' else (896,758,15,0);c=(mx,int(my+3*talk));cv2.ellipse(full,c,(int(mw*(.72-.08*talk)),max(1,int(5.5*talk))),an,0,360,(.20,.14,.30,1),-1,cv2.LINE_AA)
        im=full[oy:oy+h,ox:ox+w]*np.minimum(1,a/np.maximum(r2.fp[oy:oy+h,ox:ox+w,3:],1e-3))
    z=np.sin(t*4.6+yy*.018+xx*.012)+.5*np.sin(t*7.7+xx*.03);g=hh*(.7+.6*gust)
    return cv2.remap(im,(xx-ox-g*(6+8*z)-turn*(3+15*fw)).astype('f4'),(yy-oy-g*3.5*np.sin(t*5.3+xx*.025)-nod*(2+12*fw)).astype('f4'),cv2.INTER_LINEAR)
@cache
def TMP(k):return np.zeros_like(r2.fp)
ang=lambda a,b:np.degrees(np.arctan2(b[0]-a[0],b[1]-a[1]))
STAND=dict(lean=0,head=0,turn=0,nod=0,uL=-9,fL=4,uR=9,fR=-4,tL=-5,sL=-3,tR=5,sR=3,side=0.,jump=0.,flip=1,bob=0.,spin=0.,feet=None)
def doll(k,t,pos,z,pose={},gust=.2,bl=0.,talk=0.,armback=False,cam=1.,pin='foot'):
    """returns premultiplied layer and screen (1080x1920 space) positions of the joints; pos = ground point under the hips"""
    K=kit(k);p={**STAND,**pose};sd=p['side'];cv=np.zeros((H,W,4),'f4')
    AS=(1.10,.94) if k=='M' else (1.0,1.0)
    br=np.sin(t*2.2+(0 if k=='M' else 1.4))
    tor,(root,shL,shR,nk)=K['torso'];pel,(proot,hL,hR)=K['pelvis']
    legs=(K['side'],K['side']) if sd>.5 else (K['legL'],K['legR']);wx=1-.20*sd
    # forward kinematics with the hips at the origin, art scale, y down
    B=R_(p['lean'])*1.;B=R_(-p['lean'])                                   # + lean tips the chest to the right
    j={};mats=[]
    def limb(o,parts,angs,sc=(1.,1.),fs=(1.,1.,1.)):
        out=[];q=np.array(o,'f4')
        for (im,J),a,f_ in zip(parts,angs,fs):
            a0=ang(J[0],J[1]) if len(J)>1 else 0.;M=T_(*q)@R_(a)@np.diag([sc[1],sc[0]*f_,1.]).astype('f4')@R_(-a0)@T_(-J[0][0],-J[0][1]);out.append((im,M))
            if len(J)>1:q=(M@np.array([J[1][0],J[1][1],1.],'f4'))[:2]
        return out,q,out
    L={}
    for n,hj,lg,ta,sa in(('L',hL,legs[0],p['tL'],p['sL']),('R',hR,legs[1],p['tR'],p['sR'])):
        o=(hj-proot)*np.array([wx*(1-.62*sd),1.]);im3=lg[2];fs=(1.,1.,1.)
        if sd<=.5 and not p['spin']:                                      # seen from the front a bent leg foreshortens, it does not splay
            cr=float(np.clip((abs(p['tL'])+abs(p['tR'])-30)/60,0,1));fs=(1-.24*cr,1-.05*cr,1.);ta=17*np.tanh(ta/26);sa=ta*.25+7*np.tanh(sa/22)
        fa=(sa*.55 if sd>.5 else sa*.5);o_,e,_=limb(o,[lg[0],lg[1],(im3[0],im3[1])],[ta,sa,fa],fs=fs);L[n]=o_
        fh=o_[2][1]@np.array([im3[0].shape[1]*.5,im3[0].shape[0]-8,1.],'f4');j['foot'+n]=fh[:2]
    low=max(j['footL'][1],j['footR'][1]) if pin=='foot' else 760.
    fl=p['flip'];SC=S*z
    G=T_(pos[0]*S,pos[1]*S)@np.diag([SC*fl,SC,1.]).astype('f4')@T_(0,-low-p['jump'])
    if p['spin']:G=T_(pos[0]*S,pos[1]*S)@np.diag([SC*fl,SC,1.]).astype('f4')@R_(p['spin'])@T_(0,0 if pin!='foot' else -low-p['jump'])
    up=lambda v:(B@np.array([(v[0]-root[0])*wx,v[1]-root[1],1.],'f4'))[:2]
    sL,sR=up(shL),up(shR)+(np.array([-26*sd,0]) if sd else 0)
    arms={}
    for n,o,u,f in(('L',sL,p['uL'],p['fL']),('R',sR,p['uR'],p['fR'])):
        a,b=K['up'],K['fo'];(im,J),(im2,J2)=a,b
        if n=='R' and sd<.5:                                              # mirrored sleeve for the other side
            m=lambda q:(np.ascontiguousarray(q[0][:,::-1]),[np.array([q[0].shape[1]-1-v[0],v[1]],'f4') for v in q[1]]);a,b=MIR(k)
        s0=1+.004*br;o_,h_,_=limb(o+np.array([0,-3*br]),[a,b],[u,f],AS);arms[n]=o_;j['hand'+n]=h_
    if sd>.5:
        for im,M in arms['R']:blit(cv,im,G@M,.62)
        for im,M in L['R'][::-1]:blit(cv,im,G@M,.66)
    elif armback:
        for n in armback:
            for im,M in arms[n]:blit(cv,im,G@M,.85)
    if sd<=.5:
        for im,M in L['R'][::-1]:blit(cv,im,G@M)
    blit(cv,pel,G@np.diag([wx,1.,1.]).astype('f4')@T_(-proot[0],-proot[1]))
    for im,M in L['L'][::-1]:blit(cv,im,G@M)
    BT=B@np.diag([wx,1+.006*br,1.]).astype('f4')@T_(-root[0],-root[1]);blit(cv,tor,G@BT)
    hd=head(k,t,gust,bl,talk,p['turn']+.9*sd*1.,p['nod']);nkp=up(nk);hj=K['head'][1][0];MH=T_(nkp[0],nkp[1]-3*br)@R_(-(p['lean']*.55+p['head']))@T_(-hj[0],-hj[1]);blit(cv,hd,G@MH)
    for n in('L','R'):
        if (sd>.5 and n=='R') or (armback and n in armback):continue
        for im,M in arms[n]:blit(cv,im,G@M)
    ox,oy=K['org'];tn=p['turn']+.9*sd;E=[(397,565),(468,549)] if k=='M' else [(860,701),(938,703)]
    j['eyes']=[tuple((G@MH@np.array([x-ox+tn*16,y-oy+p['nod']*12,1.],'f4'))[:2]/S) for x,y in E]
    for n in('handL','handR','footL','footR'):j[n]=tuple((G@np.array([*j[n],1.],'f4'))[:2]/S)
    j['armL'],j['armR']=p['fL']*fl,p['fR']*fl;return np.clip(cv,0,1),j
@cache
def MIR(k):
    m=lambda q:(np.ascontiguousarray(q[0][:,::-1]),[np.array([q[0].shape[1]-1-v[0],v[1]],'f4') for v in q[1]]);return m(kit(k)['up']),m(kit(k)['fo'])
# ---- motion
def walk(ph,a=1.):
    s,c=np.sin(ph),np.cos(ph);kn=lambda c_:6+38*max(0.,c_)**1.2
    return dict(side=1.,tL=(24*s+3)*a,sL=(24*s+3)*a-kn(c)*a,tR=(-24*s+3)*a,sR=(-24*s+3)*a-kn(-c)*a,uL=-24*s*a,fL=(-24*s+20)*a,uR=24*s*a,fR=(24*s+20)*a,lean=3+1.5*np.cos(2*ph),head=-2+1.5*np.sin(2*ph))
def run(ph):
    s,c=np.sin(ph),np.cos(ph);kn=lambda c_:16+66*max(0.,c_)
    return dict(side=1.,tL=36*s+12,sL=36*s+12-kn(c),tR=-36*s+12,sR=-36*s+12-kn(-c),uL=-38*s-6,fL=-38*s+74,uR=38*s-6,fR=38*s+74,lean=11,head=-6,jump=38*abs(np.sin(ph+.6)))
def kf(s,keys,ease=True):
    """blend between poses at key times"""
    ks=[(a,{**STAND,**b}) for a,b in keys]
    if s<=ks[0][0]:return dict(ks[0][1])
    for (a,p),(b,q) in zip(ks,ks[1:]):
        if s<b:
            u=(s-a)/(b-a);u=u*u*(3-2*u) if ease else u;return {n:(p[n]*(1-u)+q[n]*u if n not in('flip','feet','side') else (p[n] if u<.5 else q[n])) for n in STAND}
    return dict(ks[-1][1])
if __name__=='__main__':
    g=C(.62,.55,.50);o=[]
    P=[('M',{}),('D',{}),('M',walk(.9)),('D',walk(2.4)),('M',run(1.)),('D',run(2.6)),('M',dict(lean=10,uL=-150,fL=-165,uR=100,fR=120,tL=-25,sL=-20,tR=30,sR=8)),('D',dict(uL=-70,fL=-160,uR=70,fR=160,tL=-14,sL=-8,tR=14,sR=8)),('M',dict(side=1,lean=22,uL=95,fL=95,uR=-40,fR=10,tL=55,sL=-5,tR=-30,sR=-55)),('D',dict(lean=14,head=10,uL=-40,fL=150,uR=40,fR=-150,tL=-35,sL=0,tR=35,sR=0,nod=1))]
    for k,p in P:
        l,j=doll(k,1.,(540,1780),1.,p);im=g*(1-l[...,3:])+l[...,:3]*1.35;o.append(cv2.resize(im,(432,768),interpolation=cv2.INTER_AREA))
    cv2.imwrite('d.png',np.clip(np.vstack([np.hstack(o[:5]),np.hstack(o[5:])])*255,0,255).astype('u1'))
