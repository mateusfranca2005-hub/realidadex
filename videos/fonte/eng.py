import skia,math,random,json
W,H=1080,1920
INK=0xFF17141A
def col(h,a=1.0):
    if isinstance(h,str):h=int(h.strip('#'),16)|0xFF000000
    return (h&0xFFFFFF)|(int(max(0,min(1,a))*255)<<24)
def F(h,a=1.0):return skia.Paint(Color=col(h,a),AntiAlias=True)
def S(h,w,a=1.0):return skia.Paint(Color=col(h,a),AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=w,StrokeCap=skia.Paint.kRound_Cap,StrokeJoin=skia.Paint.kRound_Join)
def lin(p0,p1,cs,pos=None):
    return skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([skia.Point(*p0),skia.Point(*p1)],[col(*c) if isinstance(c,tuple) else col(c) for c in cs],pos))
def rad(x,y,r,cs,pos=None):
    return skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial(skia.Point(x,y),r,[col(*c) if isinstance(c,tuple) else col(c) for c in cs],pos))
def poly(pts,close=True):
    p=skia.Path();p.moveTo(*pts[0])
    for q in pts[1:]:p.lineTo(*q)
    if close:p.close()
    return p
def smooth(pts,close=False):
    p=skia.Path();n=len(pts)
    if close:
        m=lambda a,b:((a[0]+b[0])/2,(a[1]+b[1])/2)
        p.moveTo(*m(pts[-1],pts[0]))
        for i in range(n):p.quadTo(*pts[i],*m(pts[i],pts[(i+1)%n]))
        p.close();return p
    p.moveTo(*pts[0])
    for i in range(1,n-1):
        e=pts[i+1] if i==n-2 else ((pts[i][0]+pts[i+1][0])/2,(pts[i][1]+pts[i+1][1])/2)
        p.quadTo(*pts[i],*e)
    return p
def rr(x,y,w,h,r=0):p=skia.Path();p.addRoundRect(skia.Rect.MakeXYWH(x,y,w,h),r,r);return p
def el(x,y,a,b):p=skia.Path();p.addOval(skia.Rect.MakeXYWH(x-a,y-b,2*a,2*b));return p
def sh(c,p,f,lw=4,ink=INK):
    c.drawPath(p,f if isinstance(f,skia.Paint) else F(f))
    if lw:c.drawPath(p,S(ink,lw))
def full(c,p):c.drawRect(skia.Rect.MakeXYWH(-600,-600,W+1200,H+1200),p)
def cl(x,a=0.,b=1.):return max(a,min(b,x))
def ez(t,a,b):
    if b<=a:return float(t>=a)
    x=cl((t-a)/(b-a));return x*x*(3-2*x)
def lerp(a,b,x):return a+(b-a)*x
def pop(t,a,d=.35):
    x=(t-a)/d
    if x<=0:return 0.
    if x>=1:return 1.
    return 1+2.7*(x-1)**3+1.7*(x-1)**2
class T:
    def __init__(s,c,x=0,y=0,k=1,r=0,ky=None,sk=0):s.c=c;s.a=(x,y,k,r,ky if ky is not None else k,sk)
    def __enter__(s):
        c=s.c;x,y,k,r,ky,sk=s.a;c.save();c.translate(x,y)
        if r:c.rotate(r)
        if sk:c.skew(sk,0)
        c.scale(k,ky);return c
    def __exit__(s,*a):s.c.restore()
def cam(c,z=1,cx=540,cy=900,dx=0,dy=0,r=0):
    c.translate(540+dx,900+dy);c.rotate(r);c.scale(z,z);c.translate(-cx,-cy)
_P={}
def cached(c,key,fn,*a):
    if key not in _P:
        r=skia.PictureRecorder();k=r.beginRecording(skia.Rect.MakeLTRB(-1500,-1500,4500,4500));random.seed(str(key));fn(k,*a);_P[key]=r.finishRecordingAsPicture()
    c.drawPicture(_P[key])
AB=skia.Typeface.MakeFromFile('ArchivoBlack-Regular.ttf')
_cv=skia.FontMgr().makeFromFile('Caveat.ttf') if hasattr(skia.FontMgr(),'makeFromFile') else skia.Typeface.MakeFromFile('Caveat.ttf')
def text(c,s,x,y,size,p,tf=None,align=.5):
    f=skia.Font(tf or AB,size);f.setEdging(skia.Font.Edging.kAntiAlias);w=f.measureText(s);c.drawString(s,x-w*align,y,f,p);return w
def hand(c,s,x,y,size,color,pr=1.,align=.5):
    f=skia.Font(_cv,size);w=f.measureText(s)
    c.save();c.clipRect(skia.Rect.MakeXYWH(x-w*align-20,y-size*1.2,(w+40)*pr,size*1.8))
    b=S(color,size*.035);b.setStyle(skia.Paint.kStrokeAndFill_Style);c.drawString(s,x-w*align,y,f,b);c.restore()
def vign(c,a=.6,x=540,y=860,r=1300,cc=0x05060C):
    c.drawRect(skia.Rect.MakeWH(W,H),rad(x,y,r,[(cc,0),(cc,0),(cc,a)],[0,.45,1]))
def glow(c,x,y,r,cc=0xFFC860,a=.6):c.drawCircle(x,y,r,rad(x,y,r,[(cc,a),(cc,a*.35),(cc,0)],[0,.4,1]))

# ---------- people
SK=0xF2C39B
LEAD=dict(shirt=0xC9A366,pants=0x5B4A36,hat='fedora',hatc=0x8A5A33,hair=0x3A2418)
ANA=dict(shirt=0xE0702F,pants=0x34495E,hat='pony',hair=0x7A3B1C)
LEO=dict(shirt=0x4E8B57,pants=0x3B3B46,hat='cap',hatc=0x2C5FA8,hair=0x1E1A1A,glasses=1)
ELI=dict(shirt=0x6B3E26,pants=0x3A2A20,hat='pith',hatc=0xE3D3A6,hair=0x5A4632,must=0x4A3524,coat=1)
ANT=dict(shirt=0x2C355C,pants=0x232842,hat='bald',hair=0xB8B3AB,glasses=1,tie=0xE0B030)
AUC=dict(shirt=0x7A1F2B,pants=0x2A1A1C,hat='hair',hair=0x2B1B12,tie=0xF0E6D0)
def limb(c,p,w,cc):c.drawPath(p,S(INK,w+7));c.drawPath(p,S(cc,w))
def arm(c,sx,sy,hx,hy,cc,b=1,skin=SK):
    mx,my=(sx+hx)/2,(sy+hy)/2;dx,dy=hx-sx,hy-sy;L=math.hypot(dx,dy)+1e-3;k=b*max(6,34-L*.2)
    limb(c,smooth([(sx,sy),(mx-dy/L*k,my+dx/L*k),(hx,hy)]),10,cc);sh(c,el(hx,hy,9,9),skin,3.5)
def head(c,k,look=0,mouth='smile',blink=0,brow=0,back=0,skin=SK,eyes=1,ly=0):
    hr=k['hair'];h=k['hat']
    if h=='pony':
        sh(c,smooth([(-30*(1 if look>=0 else -1),-20),(-85*(1 if look>=0 else -1),-10),(-72*(1 if look>=0 else -1),60),(-50*(1 if look>=0 else -1),20)],True),hr)
    sh(c,el(0,0,44,46),hr if back else skin,4.5)
    if not back:
        ox=look*14
        for s in(-1,1):
            ex=ox+s*15
            if blink or not eyes:c.drawPath(smooth([(ex-7,2),(ex,6),(ex+7,2)]),S(INK,3.5))
            elif eyes==2:
                sh(c,el(ex,0,11,12),0xFFFFFF,3);c.drawCircle(ex+look*3,ly*3,3.6,F(INK))
            else:c.drawOval(skia.Rect.MakeXYWH(ex-3.6,-5+ly*3,7.2,11),F(INK))
            c.drawLine(ex-9,-15-brow*4*(1)-s*brow*0+(-4*brow if s*1<0 else 4*brow)*0+ (brow<0)*(4*s*-1),ex+9,-15-brow*4+(brow<0)*(4*s),S(INK,3.5))
            if k.get('glasses'):c.drawCircle(ex,1,13,S(INK,3.5))
        if k.get('must'):sh(c,smooth([(ox-24,24),(ox-12,10),(ox,16),(ox+12,10),(ox+24,24),(ox,22)],True),k['must'],2.5)
        elif mouth=='smile':c.drawPath(smooth([(ox-9,20),(ox,27),(ox+9,20)]),S(INK,3.5))
        elif mouth=='o':sh(c,el(ox,24,6,8),0x6A1F22,3)
        elif mouth=='sad':c.drawPath(smooth([(ox-9,27),(ox,19),(ox+9,27)]),S(INK,3.5))
        else:c.drawLine(ox-8,23,ox+8,23,S(INK,3.5))
    if h in('hair','pony','cap'):
        sh(c,smooth([(-46,2),(-50,-40),(-10,-60),(40,-52),(50,-14),(46,2),(38,-20),(0,-30),(-36,-18)],True),hr,4)
    if h=='bald':
        for s in(-1,1):sh(c,smooth([(s*48,14),(s*52,-16),(s*38,-20),(s*40,10)],True),hr,3.5)
    if h=='cap':
        p=skia.Path();p.addArc(skia.Rect.MakeLTRB(-48,-58,48,30),180,180);p.close();sh(c,p,k['hatc']);d=1 if look>=0 else -1
        if not back:sh(c,smooth([(d*10,-20),(d*74,-22),(d*78,-10),(d*10,-10)],True),k['hatc'])
    if h in('fedora','pith'):
        top=smooth([(-40,-22),(-40,-66),(-14,-78),(0,-68),(14,-78),(40,-66),(40,-22)],True) if h=='fedora' else smooth([(-46,-18),(-46,-84),(0,-90),(46,-84),(46,-18)],True)
        sh(c,top,k['hatc']);sh(c,rr(-39,-38,78,13),0x3A2418 if h=='fedora' else 0x8A6B3D,3)
        sh(c,smooth([(-78,-20),(-40,-32),(40,-32),(78,-20),(40,-10),(-40,-10)],True),k['hatc'])
def man(c,x,y,s,k,la=(-34,72),ra=(34,72),walk=None,look=0,mouth='smile',t=0,brow=0,back=0,pack=0,shadow=1,item=None,skin=SK,eyes=1,lean=0,seed=0,ly=0):
    with T(c,x,y,s):
        if shadow:
            with T(c,0,0,1,0,1,-1.6):c.drawPath(el(40,-14,95,13),F(0,.25))
        bob=0;f=[(-20,0),(20,0)]
        if walk is not None:
            a=math.sin(walk);bob=-abs(math.cos(walk))*7
            f=[(a*42,-max(0,math.cos(walk))*20),(-a*42,-max(0,-math.cos(walk))*20)];d=1 if look>=0 else -1
            la=(-a*34,70);ra=ra if item else (a*34,70)
        else:bob=math.sin(t*2.2+seed)*1.6
        for i,(fx,fy) in enumerate(f):
            hx=-14 if i==0 else 14
            if walk is not None:hx=0
            limb(c,smooth([(hx,-96+bob),((hx+fx)/2+(8*(look or 0) if walk is not None else 0),-50),(fx,fy-6)]),11,k['pants'])
            d=(look>0)-(look<0) if look else (-1 if i==0 else 1);sh(c,rr(fx-10+d*5,fy-11,24,12,5),0x2A2020,3)
        with T(c,0,bob,1,lean):
            if pack:sh(c,rr(-58 if look>=0 else 10,-205,48,92,14),0x7A5A2E)
            arm(c,-28,-190,-28+la[0],-190+la[1],k['shirt'],1)
            tw=36;sh(c,smooth([(-tw,-212),(tw,-212),(tw+6,-170),(tw+2,-84),(-tw-2,-84),(-tw-6,-170)],True),k['shirt'],4.5)
            if not back:
                if k.get('tie'):sh(c,poly([(0,-202),(9,-188),(6,-140),(0,-130),(-6,-140),(-9,-188)]),k['tie'],3)
                if k.get('coat'):
                    c.drawLine(0,-205,0,-90,S(INK,3))
                    for q in(-180,-150,-120):c.drawCircle(9,q,4,F(0xF0C040))
                elif not k.get('tie'):c.drawPath(poly([(-12,-207),(0,-188),(12,-207)],False),S(INK,3))
                if not k.get('tie'):c.drawLine(-36,-104,36,-104,S(0x3A2418,8))
            elif pack:sh(c,rr(-34,-206,68,96,16),0x7A5A2E);
            if back and pack:sh(c,rr(-24,-160,48,40,8),0x936F3C,3)
            arm(c,28,-190,28+ra[0],-190+ra[1],k['shirt'],-1)
            if item:
                with T(c,28+ra[0],-190+ra[1]):item(c)
            with T(c,0,-250,1,-lean*.4):head(c,k,look,mouth,t>0 and (t*1.0+seed*1.3)%3.3<.12,brow,back,skin,eyes,ly)
# ---------- props
def lantern(c):
    glow(c,0,40,150,0xFFC860,.55);c.drawPath(smooth([(-14,18),(0,-6),(14,18)]),S(INK,4));sh(c,rr(-16,18,32,44,6),0xFFE08A);sh(c,rr(-20,12,40,9,3),0x5A4632,3);sh(c,rr(-20,58,40,9,3),0x5A4632,3)
def torch(c):
    glow(c,0,-60,190,0xFF9A3C,.5);sh(c,rr(-6,-40,12,80,4),0x6B4526);flame(c,0,-38,.8,T0[0])
T0=[0.]
def flame(c,x,y,s,t):
    w=math.sin(t*11+x)*6;v=math.sin(t*17+x*2)*8
    with T(c,x,y,s):
        sh(c,smooth([(-22,0),(-26,-30),(-6+w,-78+v),(24,-34),(22,0),(0,10)],True),0xF0641E,4);c.drawPath(smooth([(-11,0),(-13,-18),(w*.6,-46+v),(12,-18),(10,0)],True),F(0xFFD24A))
def compass(c,t=0):
    sh(c,el(0,-98,16,16),0x8A5A33);sh(c,el(0,0,86,86),0x9C5F30,6);sh(c,el(0,0,68,68),0xE9DAB5)
    for a,b,r in((-50,40,14),(52,48,10),(40,-60,12),(-62,-30,9)):c.drawCircle(a,b,r,F(0x6E3A1A,.55))
    for i in range(8):
        a=i*math.pi/4;c.drawLine(56*math.cos(a),56*math.sin(a),64*math.cos(a),64*math.sin(a),S(INK,4))
    with T(c,0,0,1,40+math.sin(t*3)*25):sh(c,poly([(0,-50),(11,0),(-11,0)]),0xC0392B,3);sh(c,poly([(0,50),(11,0),(-11,0)]),0x46505A,3)
    c.drawCircle(0,0,6,F(INK))
def snake(c,s=1,cc=0x3F7D45,lw=26,ink=INK):
    p=smooth([(-90,95),(-10,130),(95,95),(60,35),(-40,30),(-90,-20),(-30,-70),(50,-60),(62,-104)])
    with T(c,0,0,s):
        c.drawPath(p,S(ink,lw+10));c.drawPath(p,S(cc,lw));sh(c,smooth([(40,-98),(48,-140),(84,-140),(88,-102),(62,-88)],True),cc,5,ink);c.drawCircle(68,-120,5,F(ink));c.drawPath(poly([(84,-128),(108,-140),(118,-134)],False),S(0xC0392B if ink==INK else ink,4))
def sun(c,s=1,cc=0xE8B33A,ink=INK):
    with T(c,0,0,s):
        for i in range(12):
            with T(c,0,0,1,i*30):sh(c,poly([(-15,-72),(0,-128),(15,-72)]),cc,5,ink)
        sh(c,el(0,0,64,64),cc,5,ink);c.drawCircle(-20,-8,6,F(ink));c.drawCircle(20,-8,6,F(ink));c.drawPath(smooth([(-22,20),(0,36),(22,20)]),S(ink,5))
def skull(c,s=1,cc=0xEDE6D2,ink=INK):
    with T(c,0,0,s):
        sh(c,smooth([(-60,60),(-104,-20),(-80,-120),(0,-140),(80,-120),(104,-20),(60,60),(56,116),(-56,116)],True),cc,5,ink)
        for q in(-1,1):c.drawPath(el(q*38,-28,25,28),F(ink))
        c.drawPath(poly([(0,14),(13,40),(-13,40)]),F(ink))
        for q in(-26,0,26):c.drawLine(q,72,q,102,S(ink,5))
def gem(c,x,y,r,cc):sh(c,poly([(x-r,y-r*.3),(x-r*.5,y-r),(x+r*.5,y-r),(x+r,y-r*.3),(x,y+r)]),cc,3)
def vase(c,x,y,s,cc=0xE3A92B):
    with T(c,x,y,s):
        for q in(-1,1):c.drawPath(smooth([(q*22,-104),(q*62,-96),(q*40,-60)]),S(INK,12));c.drawPath(smooth([(q*22,-104),(q*62,-96),(q*40,-60)]),S(cc,5))
        sh(c,smooth([(-24,-120),(24,-120),(14,-100),(52,-60),(26,0),(-26,0),(-52,-60),(-14,-100)],True),cc,4);c.drawLine(-40,-56,40,-56,S(INK,3));c.drawPath(poly([(-34,-44),(-17,-30),(0,-44),(17,-30),(34,-44)],False),S(0x8A2A1C,5))
def idol(c,x,y,s,cc=0xE8B33A):
    with T(c,x,y,s):
        sh(c,rr(-70,-40,140,40,4),cc);sh(c,rr(-46,-150,92,112,10),cc);sh(c,rr(-60,-280,120,136,18),cc);sh(c,poly([(-60,-272),(-74,-330),(-30,-296),(0,-350),(30,-296),(74,-330),(60,-272)]),0xC8402E)
        for q in(-1,1):sh(c,rr(q*30-17,-232,34,22,4),0x2A5B52,3);sh(c,rr(q*52-12,-140,24,76,8),cc)
        sh(c,rr(-32,-184,64,20,4),0x7A1F1A,3);c.drawLine(-10,-184,-10,-164,S(INK,3));c.drawLine(10,-184,10,-164,S(INK,3))
def chest(c,x,y,s,op=0,gold=0):
    with T(c,x,y,s):
        if op>0:sh(c,poly([(-150,-110),(150,-110),(165,-110-130*op),(-165,-110-130*op)]),0x5A3519,5);sh(c,rr(-150,-128,300,30),0x1E120A,5)
        if gold:
            for i in range(11):sh(c,el(-125+i*25,-122-(i%3)*14,20,17),0xF0BE3C,3)
        sh(c,rr(-155,-115,310,115,8),0x8A5528,5)
        for q in(-38,-76):c.drawLine(-152,q,152,q,S(0x5A3519,4))
        if op<=0:
            p=skia.Path();p.moveTo(-155,-112);p.quadTo(-150,-200,-90,-200);p.lineTo(90,-200);p.quadTo(150,-200,155,-112);p.close();sh(c,p,0x9A6230,5)
        for q in(-105,105):sh(c,rr(q-13,(-115 if op>0 else -199),26,(115 if op>0 else 199),3),0xB98B3A,4)
        sh(c,rr(-24,-126,48,50,6),0xD9A83E,4);c.drawCircle(0,-104,6,F(INK));c.drawLine(0,-104,0,-90,S(INK,5))
# ---------- nature
def blob(c,x,y,r,cc,n=9,lw=4,sq=.75):
    p=skia.Path();q=[]
    for i in range(n):
        a=i/n*2*math.pi;q.append((x+r*math.cos(a)*random.uniform(.9,1.1),y+r*sq*math.sin(a)*random.uniform(.9,1.1)))
    p.moveTo(*q[0])
    for i in range(n):
        a=q[i];b=q[(i+1)%n];mx,my=(a[0]+b[0])/2-x,(a[1]+b[1])/2-y;p.quadTo(x+mx*1.45,y+my*1.45,*b)
    p.close();sh(c,p,cc,lw)
def tree(c,x,y,h,w,tr,lf,lw=4):
    sh(c,smooth([(x-w*1.6,y+20),(x-w*.6,y-60),(x-w*.5,y-h),(x+w*.5,y-h),(x+w*.6,y-60),(x+w*1.6,y+20)],True),tr,lw)
    for i in range(5):blob(c,x+random.uniform(-1,1)*w*3.2,y-h+random.uniform(-1,.6)*w*1.6,w*random.uniform(2,2.9),lf[i%len(lf)],lw=lw)
def leaf(c,x,y,L,a,cc,w=.2,lw=4):
    with T(c,x,y,1,a):
        sh(c,smooth([(0,0),(L*.3,-L*w),(L*.75,-L*w*.6),(L,0),(L*.75,L*w*.6),(L*.3,L*w)],True),cc,lw);c.drawLine(L*.08,0,L*.8,0,S(INK,3,.5))
def fern(c,x,y,L,cc,n=7,sp=150,base=-90):
    for i in range(n):leaf(c,x,y,L*random.uniform(.75,1.1),base-sp/2+sp*i/(n-1)+random.uniform(-6,6),cc[i%len(cc)],.13)
def vines(c,xs,cc=0x2C5A33):
    for x in xs:
        L=random.uniform(200,620);p=smooth([(x,-400),(x+20,L*.4),(x-16,L)]);c.drawPath(p,S(INK,13));c.drawPath(p,S(cc,7))
        for i in range(5):leaf(c,x,L*(i+1)/6,46,random.choice([20,160]),cc,.3,3)
DAY=dict(sky=[0x8FC9E8,0xDDEFD0],far=0x9CC3A5,mid=0x6FA06F,tr=0x7A5B3C,lf=[0x4F9150,0x5DA35A,0x438048],gr=0x86A855,fg=[0x2F6B3C,0x3A7D45,0x27592F])
DUSK=dict(sky=[0x27325E,0xE08A5A],far=0x4C4A72,mid=0x3C4B5E,tr=0x3A2E38,lf=[0x2D4A4C,0x35565A,0x274044],gr=0x46543F,fg=[0x16282C,0x1C3236,0x122126])
def mountains(c,y,cc,seed,amp=220,lw=4):
    p=[(-700,y+900)];x=-700
    while x<1900:p.append((x,y-random.uniform(.1,1)*amp));x+=random.uniform(130,240)
    p.append((1900,y+900));sh(c,poly(p),cc,lw)
def jbg(c,P,sc=0,ground=1330,key='j',t=0,trees=1,hor=900):
    full(c,lin((0,0),(0,hor+200),P['sky']))
    def far(k):mountains(k,hor,P['far'],1)
    def mid(k):
        for x in range(-700,1900,170):blob(k,x+random.uniform(-40,40),hor+110+random.uniform(-50,30),190,P['mid'],lw=3)
        k.drawRect(skia.Rect.MakeLTRB(-700,hor+140,1900,2200),F(P['mid']))
    def nr(k):
        sh(k,smooth([(-900,2300),(-900,ground-90),(-200,ground-120),(500,ground-90),(1200,ground-125),(2900,ground-100),(2900,2300)],True),P['gr'],4)
        for x in range(-500,2600,330):tree(k,x+random.uniform(-60,60),ground-70+random.uniform(-20,25),random.uniform(700,1000),random.uniform(34,52),P['tr'],P['lf'])
        for i in range(40):
            x=random.uniform(-700,2700);y=random.uniform(ground-40,1900);k.drawPath(poly([(x-14,y-22),(x,y),(x+4,y-28),(x+4,y),(x+20,y-20)],False),S(INK,3,.35))
    with T(c,-sc*.15):cached(c,key+'far',far)
    with T(c,-sc*.4):cached(c,key+'mid',mid)
    if trees:
        with T(c,-sc):cached(c,key+'nr',nr)
def jfg(c,P,sc=0,key='j',t=0,y=1960,top=1):
    def f(k):
        for x in range(-300,3200,420):fern(k,x+random.uniform(-60,60),y,random.uniform(270,400),P['fg'])
    def tp(k):vines(k,[random.uniform(-200,2800) for _ in range(14)],P['fg'][1])
    if top:
        with T(c,-sc*1.2+math.sin(t)*6):cached(c,key+'top',tp)
    with T(c,-sc*1.7,math.sin(t*1.3)*5):cached(c,key+'fg',f)
def bricks(c,x0,y0,x1,y1,bw,bh,cs,lw=3.5):
    y=y0;r=0
    while y<y1:
        x=x0-(bw/2 if r%2 else 0)
        while x<x1:
            w=bw*random.choice([.8,1,1.2]);k=random.choice(cs);sh(c,rr(x,y,w,bh,8),k,lw)
            if random.random()<.18:c.drawPath(poly([(x+w*.3,y+4),(x+w*.42,y+bh*.4),(x+w*.36,y+bh*.7)],False),S(INK,2.5,.5))
            x+=w
        y+=bh;r+=1
STONE=[0x8E9088,0x989A90,0x84877F,0xA1A296]
CAVE=[0x3B4152,0x424960,0x353B4B,0x474E63]
def drops(c,t,n,x0,x1,y0,y1,cc,a,sp,r=3,seed=1,up=0):
    g=random.Random(seed)
    for i in range(n):
        x=g.uniform(x0,x1);ph=g.random();v=g.uniform(.6,1.3);u=(ph+t*sp*v)%1;y=lerp(y0,y1,1-u if up else u)
        c.drawCircle(x+math.sin(t*1.3+i)*14,y,r*g.uniform(.6,1.5),F(cc,a*math.sin(u*math.pi)))
