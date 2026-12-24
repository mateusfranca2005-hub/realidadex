from eng import *
import eng
def city(c,cc=0x2A2740,win=0xFFD27A):
    for x,w,h in((-150,90,170),(-70,140,300),(70,170,420),(230,120,250),(330,90,150)):
        sh(c,poly([(x,0),(x,-h),(x+w*.2,-h),(x+w*.2,-h-26),(x+w*.8,-h-26),(x+w*.8,-h),(x+w,-h),(x+w,0)]),cc,4)
        c.drawRect(skia.Rect.MakeXYWH(x+w*.4,-h+30,w*.2,40),F(win))
    sh(c,poly([(60,-420),(155,-560),(250,-420)]),cc,4)
def fog(c,t,y,a,n=6,cc=0xDDE4F0):
    for i in range(n):
        x=((i*311+t*50*(1+i%3*.4))%1900)-400;r=330+i%3*70;c.save();c.translate(x,y+(i%3)*50);c.scale(1.6,.42);c.drawCircle(0,0,r,rad(0,0,r,[(cc,a),(cc,0)]));c.restore()
def s_jungle(c,t,d,Q):
    P=DUSK;sc=t*75
    c.save();cam(c,1+.05*t/d*2)
    full(c,lin((0,0),(0,1100),P['sky']));glow(c,700,560,430,0xFFD9A0,.6);c.drawCircle(700,560,120,F(0xFFE9C0))
    with T(c,-sc*.1):cached(c,'jm',lambda k:mountains(k,900,0x4C4A72,1,200))
    a=ez(t,Q('cidade')-.3,Q('cidade')+.6)
    if a>0:
        c.saveLayerAlpha(None,int(255*a));glow(c,660,600,420,0xFFC860,.5*a);
        with T(c,560,1010,1.15):city(c)
        c.restore()
    fog(c,t,880,.35)
    with T(c,-sc*.4):cached(c,'jmid',lambda k:[blob(k,x,1080+random.uniform(-40,30),190,P['mid'],lw=3) for x in range(-500,2200,160)]+[k.drawRect(skia.Rect.MakeLTRB(-700,1120,3000,2300),F(P['mid']))])
    def nr(k):
        sh(k,smooth([(-900,2400),(-900,1330),(0,1300),(900,1335),(1800,1300),(3200,1330),(3200,2400)],True),P['gr'],4)
        for x in(-330,20,1080,1500,1950,2500):tree(k,x,1350,1000,46,P['tr'],P['lf'])
    with T(c,-sc):cached(c,'jnr',nr)
    v=1-ez(t,Q('nunca')-.2,Q('nunca')+1.3)*.999
    x=300+t*22
    if v>.01:
        if v<.99:c.saveLayerAlpha(None,int(255*v))
        man(c,x,1420,1.7,ELI,walk=t*6,look=1,mouth='flat',pack=1,t=t+.3,ra=(46,20),item=lambda k:lantern(k))
        if v<.99:c.restore()
    if v<.99:
        glow(c,x+126,1190,90*max(v,.3),0xFFC860,.7)
    fog(c,t*1.5,1340,.25+.45*(1-v));jfg(c,P,sc,'jf',t);c.restore();vign(c,.6)
def book(c,l=None,r=None):
    sh(c,rr(-440,-300,880,610,18),0x5A3319,6);
    for q in(-1,1):
        for i in(10,5,0):sh(c,smooth([(0,-270),(q*200,-295),(q*415+q*i,-272),(q*415+q*i,276),(q*200,262),(0,286)],False),0xEBD9AE if i else 0xF3E4BD,3)
    c.drawRect(skia.Rect.MakeLTRB(-60,-268,60,280),lin((-60,0),(60,0),[(0x6B4A20,0),(0x6B4A20,.5),(0x6B4A20,0)]))
    for f,q in((l,-215),(r,215)):
        if f:
            with T(c,q,0):f(c)
def scrib(c,y0,n,seed=1,w=150):
    g=random.Random(seed)
    for i in range(n):
        x=-w;y=y0+i*34
        while x<w-20:
            L=g.uniform(20,60);c.drawPath(smooth([(x,y),(x+L*.3,y-7),(x+L*.6,y+5),(min(w,x+L),y-2)]),S(0x5A4023,3.5,.8));x+=L+14
def wood(c,key='wood',cs=(0x6B4527,0x744C2C,0x5F3D22)):
    def f(k):
        for i in range(-3,14):
            y=i*190-100;k.drawRect(skia.Rect.MakeXYWH(-600,y,2400,190),F(cs[i%3]));k.drawLine(-600,y,1800,y,S(INK,5))
            for j in range(7):x=random.uniform(-500,1500);yy=y+random.uniform(30,160);k.drawPath(smooth([(x,yy),(x+90,yy-8),(x+230,yy+6)]),S(INK,3,.3))
    cached(c,key,f)
def s_found(c,t,d,Q):
    # attic
    c.save();cam(c,1.02+.07*t/d)
    def bg(k):
        full(k,F(0x3A3140))
        for x in range(-400,1500,150):sh(k,rr(x,-300,150,1700,0),random.choice([0x4A3D4B,0x443848,0x514352]),4)
        sh(k,poly([(-500,-100),(540,-560),(1600,-100),(1600,120),(540,-330),(-500,120)]),0x5B4032,5)
        sh(k,rr(-600,1300,2400,900),0x6B4A33,5)
        for y in(1380,1480,1610,1780):k.drawLine(-600,y,1800,y,S(INK,4,.6))
        sh(k,rr(380,330,320,360,160),0x9CC0E0,8);k.drawLine(540,330,540,690,S(0x3A2A20,12));k.drawLine(380,510,700,510,S(0x3A2A20,12))
        for x,y,w,h in((60,1120,230,190),(90,950,180,170),(840,1060,260,250),(880,900,170,160)):sh(k,rr(x,y,w,h,4),0xA97B4B,5);sh(k,rr(x+w*.4,y,w*.2,h,0),0xC9A878,3)
    cached(c,'attic',bg)
    c.drawPath(poly([(400,400),(690,400),(900,1500),(300,1500)]),lin((540,400),(540,1500),[(0xCFE4FF,.34),(0xCFE4FF,0)]))
    drops(c,t,40,300,850,400,1400,0xFFFFFF,.7,.05,3,2)
    u=ez(t,Q('encontrou')-.3,Q('encontrou')+.3)
    man(c,430,1430,1.8,LEAD,la=(lerp(-34,20,u),lerp(72,20,u)),ra=(lerp(34,90,u),lerp(72,10,u)),look=1,mouth='o' if u>.5 else 'flat',t=t,brow=u,eyes=2 if u>.5 else 1)
    k=pop(t,Q('encontrou')-.1)
    if k>0:
        glow(c,665,1090,260,0xFFE3A0,.6)
        with T(c,665,1090+math.sin(t*2)*6,k,-6):
            sh(c,rr(-85,-110,170,220,10),0x7A4522,5);sh(c,rr(-62,-88,124,176,6),0x8C5229,3);snake(c,.5,0xD9A83E,20);c.drawLine(-68,-108,-68,108,S(INK,4))
    c.restore();vign(c,.6)
def s_lastpage(c,t,d,Q):
    c.save();cam(c,1.0+.18*ez(t,0,d),540+90*ez(t,1,d),860,r=-2)
    wood(c);glow(c,240,330,520,0xFFB050,.35)
    sh(c,rr(150,330,90,170,10),0xEFE3C4,5);flame(c,195,322,.9,t)
    with T(c,840,420,1.0,12):compass(c,t*.4)
    w=['Eles','ainda','estão','aqui.'];ts=[Q('“Eles'),Q('ainda'),Q('estão'),Q('aqui')]
    def R(k):
        for i,(s,q) in enumerate(zip(w,ts)):hand(k,s,[-60,-10,-20,10][i],-140+i*125,130,0x7A1414,ez(t,q-.12,q+.3))
    def L(k):scrib(k,-220,6,3);
    with T(c,540,880,1.13):
        book(c,L,R)
        with T(c,-215,120):snake(c,.75,0x9A7B45,14,0x5A4023)
    c.restore();vign(c,.75);
def s_auction(c,t,d,Q):
    c.save();cam(c,1.0+.08*t/d,540,920)
    def bg(k):
        full(k,F(0x7C2F38))
        for x in range(-500,1700,120):k.drawRect(skia.Rect.MakeXYWH(x,-600,60,1700),F(0x86353F))
        sh(k,rr(-600,1060,2400,1200),0x8D5A33,5)
        sh(k,rr(-600,820,2400,240),0x5A2C22,5)
        for x in range(-560,1700,190):sh(k,rr(x,850,150,180,4),0x6B382B,4)
        for x,y,w,h,q in((70,330,240,300,0x7FA6B8),(780,350,240,280,0xB9A05E)):
            sh(k,rr(x,y,w,h,4),0xD9A83E,6);sh(k,rr(x+24,y+24,w-48,h-48),q,4)
        sh(k,poly([(94,560),(170,470),(230,530),(286,460),(286,606),(94,606)]),0x4E7D5A,3)
        sh(k,smooth([(815,606),(830,545),(900,530),(970,545),(985,606)],True),0x2C355C,4)
        with T(k,900,480,1.25):head(k,ANT,0)
        for s in(-1,1):sh(k,smooth([(540+s*620,-300),(540+s*400,-300),(540+s*440,300),(540+s*560,800),(540+s*620,1060)],True),0xA52A35,5)
        sh(k,rr(360,250,360,96,8),0x2B2238,6);text(k,'LEILÃO',540,322,70,F(0xE9C25A))
        sh(k,rr(-600,1230,2400,1200),0xA06B3E,5)
    cached(c,'auc',bg)
    glow(c,560,760,420,0xFFE9B0,.4)
    b=Q('comprou');hit=max(0,1-abs(t-b-.55)*5)
    man(c,250,1150,1.35,AUC,la=(-30,60),ra=(70,-50+90*hit),look=1,mouth='o' if int(t*7)%2 else 'smile',t=t,item=lambda k:(k.drawLine(0,20,0,-30,S(0x8A5528,9)),sh(k,rr(-28,-52,56,30,5),0x8A5528)))
    sh(c,rr(150,980,220,270,6),0x5A3519,5);sh(c,rr(130,955,260,34,6),0x6E4322,5)
    sh(c,rr(440,1090,400,150,6),0x3B2E52,5);
    chest(c,640,1090,1.0+.12*pop(t,Q('baú')-.1)*(1-ez(t,Q('baú')+.2,Q('baú')+.6)))
    if t>b+.5:
        with T(c,640,775,pop(t,b+.5),-8):sh(c,rr(-130,-44,260,84,8),0xC0392B,6);text(c,'VENDIDO',0,22,50,F(0xFFFFFF))
    # crowd
    for i,x in enumerate((70,300,820,1030)):
        man(c,x,1720+(i%2)*40,1.75,[LEO,ANA,dict(AUC,shirt=0x3B5A78),dict(LEAD,hat='hair')][i],back=1,t=t,seed=i,shadow=0)
    u=pop(t,Q('antiquário')-.2)
    man(c,560,1700,1.9,ANT,la=(-30,65),ra=(70,lerp(60,-120,min(u,1.05))),look=1 if t<b else 0,mouth='smile',t=t,shadow=0,item=lambda k:(k.drawLine(0,10,0,-40,S(0xD9B98A,10)),sh(k,el(0,-80,48,48),0xF4F0E4),text(k,'97',0,-62,48,F(0xC0392B))))
    c.restore();vign(c,.45)
def bw_photo(c,w=190,h=150,seed=0):
    sh(c,rr(-w/2-14,-h/2-14,w+28,h+44,3),0xF4ECD8,4);sh(c,rr(-w/2,-h/2,w,h),0xB79A6B,3)
    if seed==0:sh(c,poly([(-w/2,h/2),(-w*.2,-h*.2),(w*.05,h*.15),(w*.25,-h*.3),(w/2,h/2)]),0x7C6440,3)
    elif seed==1:
        with T(c,0,20,.85):head(c,dict(ELI,hatc=0xD6BE90,hair=0x6B5333),0,skin=0xD8BA88)
    elif seed==3:
        c.drawRect(skia.Rect.MakeXYWH(-w/2,-h/2,w,h),F(0x9CCFD8));sh(c,rr(-w*.28,-h*.42,w*.56,h*.92),0x9A9C92,3);sh(c,rr(-12,-10,24,h*.5+10),0x15181E,2)
        for x,k in((-50,LEO),(0,LEAD),(50,ANA)):man(c,x,h/2,.27,k,shadow=0)
        c.drawRect(skia.Rect.MakeXYWH(-w/2,-h/2,w,h),S(INK,3))
    else:
        with T(c,-20,h/2,.33):city(c,0x6B5434,0xD9C08E)
def oldmap(c,route=1.,back=0):
    sh(c,smooth([(-330,-215),(-100,-232),(140,-212),(335,-228),(322,-40),(338,220),(110,212),(-120,232),(-335,214),(-322,30)],True),0xE4C98F if not back else 0xDABD82,6)
    c.drawLine(-110,-222,-112,222,S(0x8A6A38,3,.5));c.drawLine(112,-216,110,214,S(0x8A6A38,3,.5))
    if back:return
    sh(c,smooth([(-240,-120),(-120,-170),(10,-120),(60,-20),(0,60),(-60,170),(-130,120),(-180,20),(-260,-20)],True),0xBFA05C,4,0x5A4023)
    for x,y in((-160,-70),(-120,-90),(-80,-60)):c.drawPath(poly([(x-22,y+20),(x,y-20),(x+22,y+20)],False),S(0x5A4023,5))
    c.drawPath(smooth([(130,-140),(170,-120),(210,-140),(250,-120)]),S(0x5A4023,4));c.drawPath(smooth([(140,60),(180,80),(220,60),(260,80)]),S(0x5A4023,4))
    p=S(0xA82318,8);p.setPathEffect(skia.DashPathEffect.Make([20,18],0));c.save();c.clipRect(skia.Rect.MakeLTRB(-60-1,-300,-60+320*route,300) if route<1 else skia.Rect.MakeLTRB(-400,-300,400,300));c.drawPath(smooth([(260,150),(180,170),(100,100),(60,20),(-60,20)]),p);c.restore()
    c.drawLine(-85,0,-45,40,S(0xA82318,12));c.drawLine(-45,0,-85,40,S(0xA82318,12))
def s_chest(c,t,d,Q):
    c.save();cam(c,1+.05*t/d)
    def bg(k):
        full(k,lin((0,0),(0,1500),[0x31402F,0x4B5A3E]))
        for r in range(4):
            y=120+r*270;x=-300;sh(k,rr(-600,y+200,2400,30),0x5A3519,5)
            while x<1400:
                w=random.uniform(36,64);h=random.uniform(130,190);sh(k,rr(x,y+200-h,w,h,4),random.choice([0x8E3B32,0x3A6178,0xB98B3A,0x4E7D5A,0x6B4A7A]),4);k.drawLine(x+8,y+220-h,x+w-8,y+220-h,S(0xE9D9A0,4));x+=w+random.choice([0,0,0,30])
        sh(k,rr(-600,1260,2400,900),0x7A4B2A,6);k.drawRect(skia.Rect.MakeXYWH(-600,1290,2400,14),F(0x9A6538))
    cached(c,'shop',bg);o=pop(t,.1,.5)
    glow(c,540,1010,560,0xFFD98A,.6*cl(o));chest(c,540,1330,1.9,max(o,.01))
    for q,(x,y),r,s,f in((Q('bússola')-.15,(300,720),-10,1.35,lambda k:compass(k,t)),(Q('fotografias')-.25,(770,640),9,1.25,None),(Q('mapa')-.15,(540,370),-3,1.05,lambda k:oldmap(k))):
        u=pop(t,q,.5)
        if u<=0:continue
        yy=lerp(1050,y,u)+math.sin(t*2+x)*8
        with T(c,lerp(540,x,u),yy,s*max(.05,u),r):
            if f:f(c)
            else:
                for i,(a,b,e) in enumerate(((-60,30,-14),(50,-30,10),(0,70,-2))):
                    with T(c,a,b,1,e):bw_photo(c,seed=i)
    drops(c,t,26,200,900,300,1100,0xFFE9A8,.9,.12,4,5,1);c.restore();vign(c,.5)
def s_mapback(c,t,d,Q):
    c.save();cam(c,1.0+.12*ez(t,0,d),540,840,r=1.5);wood(c);glow(c,860,240,560,0xFFB050,.35)
    sh(c,el(230,1290,110,110),0xD8D0C0,5);sh(c,el(230,1290,78,78),0x3A1E12,4)
    with T(c,870,1270,.95,20):compass(c,t*.3)
    sh(c,rr(820,260,90,170,10),0xEFE3C4,5);flame(c,865,252,.9,t)
    u=ez(t,.25,.95);a=math.cos(u*math.pi);kx=max(.03,abs(a))
    c.save();c.translate(540,800);c.scale(1.45*kx,1.45);oldmap(c,1,u>.5);c.restore()
    if u>=1:
        with T(c,540,800):
            hand(c,'Capitão',0,-10,220,0x3A1E10,ez(t,Q('Capitão')-.15,Q('Capitão')+.5));hand(c,'Elias',20,190,240,0x3A1E10,ez(t,Q('Elias')-.1,Q('Elias')+.5))
            e=ez(t,Q('Elias')+.5,Q('Elias')+.9)
            if e>0:c.drawPath(smooth([(-180,240),(20,225),(-180+400*e,238)]),S(0x3A1E10,7))
    c.restore();vign(c,.65)
def s_portrait(c,t,d,Q):
    c.save();cam(c,1.03+.08*t/d,540,820)
    def bg(k):
        full(k,F(0xC6A66E))
        k.drawRect(skia.Rect.MakeLTRB(-600,-600,1700,1200),lin((0,0),(0,1200),[0xD9BE8B,0xB08F58]));mountains(k,1000,0x9A7C4B,3,340)
        sh(k,rr(-600,1230,2400,1000),0x8F7040,5)
        sh(k,poly([(60,1240),(540,480),(1020,1240)]),0xA98A55,5)
        for y in(1100,960,820,680):k.drawLine(540-(y-480)*.63,y,540+(y-480)*.63,y,S(INK,4,.6))
    cached(c,'port',bg)
    v=1-ez(t,Q('desapareceu'),Q('desapareceu')+.9)
    se=dict(ELI,shirt=0x7A5C34,pants=0x54401F,hatc=0xDCC596,hair=0x5A4424)
    if v<1:
        p=S(0x5A4023,7,.8*(1-v));p.setPathEffect(skia.DashPathEffect.Make([20,16],0));c.drawPath(smooth([(445,1400),(450,1010),(470,840),(540,790),(610,840),(630,1010),(635,1400)]),p)
        text(c,'?',540,1130,200,F(0x5A4023,.8*(1-v)))
    if v>.01:
        c.saveLayerAlpha(None,int(v*255));man(c,540,1410,2.15,se,la=(-50,60),ra=(48,60),mouth='flat',t=0,skin=0xD9B985);c.restore()
    f=Q('fortuna')
    for i,(x,fn) in enumerate(((180,lambda:idol(c,190,1420,1.0)),(1,lambda:vase(c,330,1450,1.1)),(1,lambda:chest(c,850,1440,1.1,.9,1)),(1,lambda:vase(c,680,1470,.9)))):
        u=pop(t,f-.2+i*.16)
        if u>0:
            c.save();c.translate(0,-90+1350*(1-u));c.scale(1,u);fn();c.restore()
    if t>f:drops(c,t,24,80,1000,900,1420,0xFFF2B8,1,.25,6,8,1)
    c.restore()
    c.drawPath(rr(20,20,1040,1880,30),S(0xF1E6CC,44));c.drawPath(rr(42,42,996,1836,20),S(INK,4))
    g=random.Random(int(t*12))
    for _ in range(3):x=g.uniform(60,1020);c.drawLine(x,60,x+g.uniform(-4,4),1860,S(0xF7ECD0,2,.35))
    vign(c,.5,cc=0x2A1808)
def s_river(c,t,d,Q):
    P=DAY;sc=t*50;c.save();cam(c,1.0+.06*t/d)
    full(c,lin((0,0),(0,1000),P['sky']));c.drawCircle(250,380,95,F(0xFFF1B8));glow(c,250,380,320,0xFFF1B8,.6)
    for i in range(3):
        x=(i*480-t*14)%1500-200
        for a,b,r in((0,0,60),(70,-22,74),(150,0,56)):c.drawOval(skia.Rect.MakeXYWH(x+a-r,430+i*90+b-r*.55,r*2,r*1.1),F(0xFFFFFF,.85))
    with T(c,-sc*.2):cached(c,'rfar',lambda k:mountains(k,900,P['far'],4,300))
    def bank(k):
        for x in range(-400,2600,190):tree(k,x,1090,random.uniform(280,430),24,P['tr'],P['lf'],3.5)
        for x in range(-500,2700,150):blob(k,x,1070,130,random.choice(P['lf']),lw=3.5)
    with T(c,-sc*.8):cached(c,'rbank',bank)
    c.drawRect(skia.Rect.MakeLTRB(-600,1100,1700,2400),lin((0,1100),(0,1900),[0x6FA9A0,0x2F6B70]));c.drawLine(-600,1100,1700,1100,S(INK,5))
    g=random.Random(4)
    for i in range(46):
        y=g.uniform(1130,1900);k=(y-1000)/500;x=(g.uniform(0,1700)-sc*(1+k*1.6))%1700-300;c.drawPath(smooth([(x,y),(x+34*k,y-9*k),(x+70*k,y)]),S(0xD6F0E6,5*k,.6))
    bob=math.sin(t*2.4)*9;bx=lerp(330,560,ez(t,0,d))
    with T(c,bx,1400+bob,1.0,math.sin(t*2.4+.8)*1.6):
        man(c,-215,20,1.35,ANA,look=1,mouth='smile',t=t,shadow=0,seed=1,pack=1);man(c,-10,20,1.35,LEO,look=1,mouth='o',t=t,shadow=0,seed=2,ra=(70,-60))
        man(c,200,20,1.4,LEAD,look=1,mouth='flat',t=t,shadow=0,seed=3,ra=(60,-54),la=(-46,60))
        sh(c,smooth([(-400,-70),(-330,-40),(330,-40),(430,-100),(330,70),(-320,70)],True),0x9A5A2E,6);c.drawPath(smooth([(-350,-10),(0,6),(370,-30)]),S(0xE9C25A,10))
        c.drawPath(smooth([(-430,72),(-200,88),(0,72),(200,88),(440,70)]),S(0xEAF8F2,9,.9))
    k=pop(t,Q('América')-.3)
    if k>0:
        with T(c,800,560,k,5):
            sh(c,rr(-190,-230,380,460,8),0xE4C98F,6)
            sh(c,smooth([(-60,-190),(30,-180),(80,-130),(140,-80),(150,-40),(100,30),(50,80),(10,130),(-20,200),(-50,190),(-50,90),(-60,10),(-110,-50),(-100,-130)],True),0x6FA06F,5)
            r=(t*1.3%1);c.drawCircle(-20,-70,16+50*r,S(0xC0392B,6,1-r));c.drawCircle(-20,-70,15,F(0xC0392B))
    jfg(c,P,sc*1.3,'rf',t,1980,0);c.restore();vign(c,.3)
def s_walk(c,t,d,Q):
    # two days: day -> night -> day
    sc=t*150;c.save();cam(c,1.04)
    stop=0
    jbg(c,DAY,sc,1330,'w')
    for i,k in enumerate((LEO,ANA,LEAD)):
        man(c,230+i*230,1430,1.6,k,walk=t*8+i*1.1,t=t,seed=i+.5,look=1,mouth='flat' if t<Q('encontraram') else 'o',pack=1,eyes=1 if t<Q('encontraram') else 2)
    u=t/max(.1,Q('encontraram')-.1)
    with T(c,900,1210,1,-35+20*math.sin(t*9)):
        pass
    jfg(c,DAY,sc,'wf',t);c.restore()
    n=max(0,math.sin(cl(u)*2*math.pi*1-math.pi/2)*.5+.5) if u<1 else 0
    if n>0:
        c.drawRect(skia.Rect.MakeWH(W,H),F(0x0A1238,.68*n))
        g=random.Random(3)
        for i in range(26):x=g.uniform(0,W);y=g.uniform(500,1500);c.drawCircle(x+math.sin(t*2+i)*20,y,4,F(0xE8FF8A,n*(.5+.5*math.sin(t*5+i))))
        for i in range(3):glow(c,230+i*230+70,1200,200,0xFFD27A,.4*n)
    a=cl(u)*2%1
    vign(c,.45)
def temple(k):
    bricks(k,-60,420,1140,1360,170,92,STONE)
    for i,(x,y,w) in enumerate(((-120,330,1320),(20,240,1040),(160,150,760))):sh(k,rr(x,y,w,92,6),[0x8E9088,0x9A9C92,0xA6A79B][i],5)
    for x in(190,370,620,800):sh(k,rr(x,470,92,880,6),0xA9AA9E,5);sh(k,rr(x-16,440,124,46,6),0xB4B5A8,5)
    sh(k,rr(466,780,150,580,75),0x15181E,6)
    with T(k,540,320,.8):skull(k,.8,0xB9B9AA)
    for i in range(30):blob(k,random.uniform(-60,1140),random.choice([170,250,340,440])+random.uniform(-10,20),random.uniform(26,60),random.choice([0x4F9150,0x3E7A44]),lw=3)
def waterfall_bg(c,t,open_=1.,z=0):
    full(c,lin((0,-100),(0,1000),[0x9AD0E6,0xE3F0D6]))
    def cl_(k):
        sh(k,smooth([(-700,2300),(-700,60),(-300,20),(60,70),(180,400),(90,900),(120,1500),(100,2300)],True),0x6E7468,6);sh(k,smooth([(1780,2300),(1780,60),(1380,20),(1020,70),(900,400),(990,900),(960,1500),(980,2300)],True),0x666C61,6)
        for i in range(40):x=random.choice([random.uniform(-250,60),random.uniform(1020,1330)]);y=random.uniform(120,1300);k.drawPath(poly([(x,y),(x+30,y+40),(x+16,y+90)],False),S(INK,4,.45))
        for x in list(range(-300,140,80))+list(range(960,1400,80)):blob(k,x,60+random.uniform(-40,40),120,random.choice(DAY['lf']))
        for x,y in((40,560),(1040,640),(20,1000),(1060,1080)):fern(k,x,y,150,DAY['lf'],6,170)
    with T(c,150,190,.72):cached(c,'temple',temple)
    # water curtain
    o=open_;g=random.Random(9)
    for i in range(30):
        x=100+i*30.5;ed=abs(x-540)/440;a=lerp(.96,.12+.75*max(0,ed-.35),o);w=32
        c.drawRect(skia.Rect.MakeXYWH(x-w/2,60,w,1250),F([0xBFE6F2,0xA6D8EA,0xD9F2F8][i%3],a))
        for j in range(4):y=(g.random()*1250+t*1100*(1+i%3*.15))%1250+60;c.drawLine(x,y,x,min(1310,y+90+30*(i%3)),S(0xFFFFFF,6,a*.9))
    sh(c,rr(80,30,920,44,20),0x8CCBE0,5);cached(c,'cliff',cl_)
    c.drawRect(skia.Rect.MakeLTRB(-600,1300,1700,2400),lin((0,1300),(0,1900),[0x5FA9B8,0x2C6A7E]));c.drawLine(-600,1300,1700,1300,S(INK,4,.5))
    for i in range(16):x=80+i*62;r=50+18*math.sin(t*6+i*1.7);c.drawCircle(x,1305,r,F(0xF4FCFF,.85))
    sh(c,smooth([(-700,2300),(-700,1420),(100,1400),(560,1440),(1000,1400),(1800,1420),(1800,2300)],True),0x7FA050,5)
def s_waterfall(c,t,d,Q):
    c.save();z=lerp(1.5,1.0,ez(t,0,2.6));cam(c,z,540,lerp(620,900,ez(t,0,2.6)));o=ez(t,Q('escondida')-.9,Q('escondida')+.6)
    waterfall_bg(c,t,o*.92+.05)
    f=Q('nenhum')+.45;pose=t>f-.35
    for i,(x,k) in enumerate(((270,LEO),(540,LEAD),(810,ANA))):
        if pose:man(c,x,1560,1.6,k,t=t,seed=i,mouth='smile',pack=0,la=(-46,40),ra=(46,40))
        else:man(c,x,1560,1.6,k,t=t,seed=i,back=1,pack=1,ra=(60,-70) if i==1 and t>1.5 else(34,72))
    jfg(c,DAY,0,'wff',t,2010);c.restore();vign(c,.35)
    if t>f:
        a=1-ez(t,f,f+.5);c.drawRect(skia.Rect.MakeWH(W,H),F(0xFFFFFF,a))
        if t<f+1.2:
            for sx in(0,1):
                for sy in(0,1):x=110+sx*860;y=260+sy*1080;p=S(0xFFFFFF,10);c.drawLine(x,y,x+(90 if sx==0 else -90),y,p);c.drawLine(x,y,x,y+(90 if sy==0 else -90),p)
def symwall(c,t,g,press=0,op=0,question=0):
    """g: glow triple; op: door opening 0..1"""
    def side(k):
        bricks(k,-500,-300,1600,1420,210,130,STONE)
        for x in(-40,960):sh(k,rr(x,120,160,1240,8),0xA5A699,6);sh(k,rr(x-20,90,200,70,8),0xB1B2A5,5)
        sh(k,rr(-100,-20,1280,130,8),0xA5A699,6)
        for i in range(9):k.drawPath(poly([(20+i*125,30),(60+i*125,30),(60+i*125,70),(90+i*125,70)],False),S(INK,7,.55))
        vines(k,[-60,60,150,930,1010,1120],0x3E7A44)
        sh(k,rr(-600,1360,2400,900),0x6E7066,6)
        for i in range(12):k.drawLine(540+(i-6)*150,1360,540+(i-6)*330,2100,S(INK,4,.4))
    c.save();
    cached(c,'side',side)
    c.save();c.clipRect(skia.Rect.MakeLTRB(124,114,956,1360))
    # stairs behind
    c.drawRect(skia.Rect.MakeLTRB(120,110,960,1360),F(0x0B0D14))
    if op>0:
        for i in range(12):
            u=i/12;y=1360-560*(1-(1-u)**1.6);hw=lerp(410,95,1-(1-u)**1.4);k=lerp(1,.12,u);sh(c,rr(540-hw,y-60*(1-u)-10,2*hw,70*(1-u)+16),skia.Paint(Color=0xFF000000|(int(120*k)<<16)|(int(108*k)<<8)|int(100*k),AntiAlias=True),4)
        glow(c,540,780,300,0xFFB040,.55*op)
        for q in(-1,1):glow(c,540+q*330,560,220,0xFF9A3C,.5);flame(c,540+q*330,600,1.0,t)
    def door(k):
        bricks(k,120,110,960,1360,280,250,[0x9C9E92,0x94968B,0xA3A598],5)
        for i in range(3):k.drawPath(el(270+i*270,700,128,150),F(0x7C7F76));k.drawPath(el(270+i*270,700,128,150),S(INK,6))
    for q in(-1,1):
        c.save();c.translate(q*op*425,0);c.clipRect(skia.Rect.MakeLTRB(120,110,540,1360) if q<0 else skia.Rect.MakeLTRB(540,110,960,1360));cached(c,'door',door)
        for i,fn in enumerate((snake,sun,skull)):
            x=270+i*270;a=g[i]
            if a>0:glow(c,x,700,230,[0x6CFF8A,0xFFD24A,0xFF6A5A][i],.75*a)
            with T(c,x,700+(8*press if i==0 else 0),(.9+.06*a)*(1-.07*press*(i==0))):
                cc=[(0x5C6A58,0x58B368),(0x77725A,0xF2BE3A),(0x7E7E74,0xF3E9DA)][i][a>.4];fn(c,.86,cc)
        if op>0:c.drawLine(540,110,540,1360,S(INK,8))
        c.restore()
    c.restore();c.restore()
def s_symbols(c,t,d,Q):
    a,b,e=Q('serpente'),Q('sol'),Q('caveira');q=Q('qual');c.save();cam(c,1.0+.08*ez(t,0,d),540,820)
    if t<Q('diário')-.2:g=[ez(t,x-.15,x+.15) for x in(a,b,e)]
    elif t<q-.2:g=[.0+.6*max(0,math.sin(t*5-i*2)) for i in range(3)]
    else:
        g=[0,0,0];g[int((t-q)*4.5)%3]=1
    symwall(c,t,g)
    man(c,200,1560,1.55,ANA,back=1,t=t,pack=1,seed=1);man(c,890,1560,1.55,LEO,back=1,t=t,pack=1,seed=2);
    if t>Q('diário')-.2:man(c,545,1590,1.6,LEAD,back=1,t=t,seed=3,pack=1)
    c.restore();vign(c,.6)
    if t>q-.2:
        with T(c,540,330,pop(t,q-.2)*(1+.05*math.sin(t*8)),math.sin(t*4)*5):text(c,'?',0,110,330,S(INK,34));text(c,'?',0,110,330,F(0xFFD93B))
def s_pages(c,t,d,Q):
    c.save();cam(c,1.0+.1*t/d,540,860,r=1.2)
    def bg(k):
        full(k,F(0x5E645C));bricks(k,-400,-300,1500,2300,300,200,[0x6B7068,0x62675F,0x73786F],4)
        for i in range(16):blob(k,random.uniform(-200,1300),random.choice([random.uniform(-100,250),random.uniform(1500,2000)]),random.uniform(50,120),random.choice(DAY['lf']),lw=4)
    cached(c,'pg',bg);glow(c,540,820,700,0xFFE7A8,.4)
    s0=Q('serpente')-.5;per=.62;n=max(0,(t-s0)/per);i=int(n);u=n-i if t>s0 else 0
    def pg(j):
        def f(k):
            scrib(k,-225,2+j%2,j);scrib(k,190,2,j+50)
            with T(k,[0,20,-20][j%3],0,1.0+.12*(j%3),[0,12,-10][j%3]):snake(k,1,[0x8FAE6B,0xB98B3A,0x7FA08A][j%3],18,0x4A3420)
        return f
    with T(c,540,850,1.13):
        book(c,pg(2*i),pg(2*i+3 if u>0 else 2*i+1))
        if u>0:
            a=math.cos(ez(u,0,.75)*math.pi);
            if abs(a)>.02 and u<.75:
                c.save();c.scale(a,1);c.skew(0,-.12*math.sin(ez(u,0,.75)*math.pi)*(1 if a>0 else -1));sh(c,rr(0,-275,412,552,6),0xF6E8C4,4)
                with T(c,215,0,1 if a>0 else -1,0,1):pg(2*i+1 if a>0 else 2*i+2)(c)
                c.restore()
            elif u>=.75:
                pass
    # thumbs
    for q in(-1,1):
        limb(c,smooth([(540+q*640,1420),(540+q*560,1290),(540+q*470,1150)]),90,LEAD['shirt']);sh(c,smooth([(540+q*530,1200),(540+q*420,1190),(540+q*370,1080),(540+q*420,1040),(540+q*520,1080)],True),SK,6)
    c.restore();vign(c,.6)
def s_press(c,t,d,Q):
    p=Q('pressionou');b=Q('estrondo');m=Q('mover')-.7;pr=ez(t,p+.1,p+.35);op=ez(t,m,m+3.2)
    sk=(12*math.exp(-(t-b)*1.1) if t>b else 0)+(5 if m<t<m+3.2 else 0);dx=math.sin(t*71)*sk;dy=math.cos(t*83)*sk
    c.save();z=lerp(1.5,1.0,ez(t,b-.15,b+.5));cam(c,z*(1+.25*ez(t,m+2,d)),lerp(400,540,ez(t,b-.15,b+.5)),lerp(820,840,op),dx,dy)
    symwall(c,t,[max(pr,.0) if op<1 else 0,0,0],pr,op)
    if t<b-.05:
        man(c,475,1390,1.7,LEAD,look=-1,la=(lerp(-60,-84,ez(t,0,p+.2)),lerp(-40,-162,ez(t,0,p+.2))),mouth='flat',t=t,pack=1)
    else:
        sc=op>.05
        for i,(x,k) in enumerate(((190,ANA),(545,LEAD),(890,LEO))):
            man(c,x+(0 if op>0 else dx),1580,1.55,k,back=1,t=t,seed=i,pack=1,la=(-60,-20) if t<m+1.5 else(-34,72),ra=(60,-20) if t<m+1.5 else(34,72))
    if t>b:
        g=random.Random(5)
        for i in range(34):
            x=g.uniform(60,1020);v=((t-b)*g.uniform(.5,1.1)+g.random())%1;y=lerp(-60,1450,v*v);r=g.uniform(5,18)
            if t<m+3.4:sh(c,poly([(x-r,y),(x,y-r),(x+r,y+r*.3),(x,y+r)]),0x8A8C82,3)
        a=.55*(1-ez(t,m+3,d));fog(c,t*3,1330,a,7,0xC9C4B4)
    c.restore();vign(c,.65)
def cave(k):
    full(k,F(0x232838));bricks(k,-500,-300,1600,1240,230,140,CAVE,4)
    for x in(40,300,700,960):sh(k,rr(x-10,60,90,1190,6),0x525A70,5);sh(k,rr(x-30,30,130,60,6),0x5E6780,5);sh(k,rr(x-30,1180,130,60,6),0x5E6780,5)
    sh(k,rr(-600,-200,2400,240),0x2E3445,6)
    for x in range(-60,1200,95):sh(k,poly([(x-34,36),(x+34,36),(x,random.uniform(90,190))]),0x2E3445,4)
    sh(k,rr(-600,1236,2400,1200),0x4A4658,6)
    for i in range(12):k.drawLine(540+(i-6)*130,1236,540+(i-6)*330,2100,S(INK,4,.45))
    for y in(1300,1400,1550,1760):k.drawLine(-600,y,1700,y,S(INK,4,.4))
def gold(k):
    def pile(x,y,w,h):
        sh(k,smooth([(x-w,y),(x-w*.6,y-h*.55),(x,y-h*1.25),(x+w*.6,y-h*.55),(x+w,y)],True),0xC98F22,5)
        for i in range(int(w*.55)):
            a=random.uniform(-.9,.9);yy=y-random.uniform(0,h*.85*(1-abs(a)));sh(k,el(x+a*w,yy,17,12),random.choice([0xF2C443,0xE9B431,0xFFD863]),3)
        for i in range(5):a=random.uniform(-.6,.6);gem(k,x+a*w,y-random.uniform(10,h*.5),15,random.choice([0xD8344A,0x3AA0D8,0x3CBF7A]))
    idol(k,130,1290,1.3);idol(k,955,1290,1.3,0xD9A83E);pile(300,1330,240,190);pile(830,1340,230,210);vase(k,480,1310,1.05);chest(k,40,1440,1.05,.9,1);chest(k,1030,1450,1.05,.9,1);vase(k,250,1450,1.2,0xC8743A);vase(k,800,1450,1.1)
def s_treasure(c,t,d,Q):
    c.save();cam(c,lerp(1.32,1.02,ez(t,0,2.4)),540,lerp(1180,900,ez(t,0,2.4)));cached(c,'cave',cave);g=ez(t,0,1.6)
    for x in(215,865):glow(c,x,600,420,0xFF9A3C,.55*g);sh(c,rr(x-8,600,16,110),0x5A3519,4);sh(c,rr(x-26,585,52,24,4),0x7A7F90,4);flame(c,x,588,1.1,t)
    cached(c,'gold',gold);glow(c,540,1200,700,0xFFC93C,.32*g)
    for i,(x,k) in enumerate(((330,ANA),(545,LEAD),(755,LEO))):
        man(c,x,1680,1.5,k,back=1,t=t,seed=i,pack=1,la=(-70,-60) if i==0 and t>1 else(-34,72),ra=(66,-50) if i==2 and t>1.4 else(34,72))
    gg=random.Random(2)
    for i in range(22):
        x,y=gg.uniform(20,1060),gg.uniform(1080,1450);a=max(0,math.sin(t*4+i*1.9))**4
        if a>.05:c.drawPath(poly([(x,y-22*a),(x+5,y-5),(x+22*a,y),(x+5,y+5),(x,y+22*a),(x-5,y+5),(x-22*a,y),(x-5,y-5)]),F(0xFFFBE0,a))
    drops(c,t,30,100,980,300,1300,0xFFD98A,.7,.06,3,4,1);c.restore();vign(c,.7)
def throne(c):
    sh(c,rr(-190,-560,380,560,14),0x59485F,7);sh(c,poly([(-190,-552),(-150,-660),(-70,-600),(0,-710),(70,-600),(150,-660),(190,-552)]),0x6A5670,7)
    gem(c,0,-655,20,0xD8344A)
    sh(c,rr(-150,-520,300,330,8),0x7A2030,5);sh(c,rr(-215,-200,430,70,8),0x6A5670,6);sh(c,rr(-190,-130,380,130),0x4A3B50,6)
    for q in(-1,1):sh(c,rr(q*195-34,-310,68,310,10),0x6A5670,6);sh(c,el(q*195,-318,42,30),0xC9A23A,5)
def elias_sit(c,eyes=0,photo=1,dark=0,lift=0):
    sk=0xC9CDBB
    # seated, frontal; seat at y=-200
    for q in(-1,1):limb(c,smooth([(q*32,-215),(q*62,-196),(q*66,-170)]),24,ELI['pants']);limb(c,smooth([(q*66,-175),(q*68,-90),(q*66,-14)]),22,ELI['pants']);sh(c,rr(q*66-24,-22,48,26,8),0x2A2020,4)
    sh(c,smooth([(-66,-400),(66,-400),(80,-330),(70,-196),(-70,-196),(-80,-330)],True),ELI['shirt'],6);c.drawLine(0,-396,0,-200,S(INK,4))
    for y in(-360,-310,-260):c.drawCircle(13,y,6,F(0xF0C040))
    for q in(-1,1):limb(c,smooth([(q*66,-380),(q*118,-300),(q*46,-262)]),20,ELI['shirt'])
    if photo:
        with T(c,0,-262,.62,-3):bw_photo(c,170,120,3)
    for q in(-1,1):sh(c,el(q*48,-258,16,14),sk,4)
    with T(c,0,-468,1.62,0 if eyes else 5):head(c,ELI,0,brow=0,skin=sk,eyes=2 if eyes else 0)
def thr_bg(c,t,l=1):
    cached(c,'cave',cave)
    for x in(215,865):
        glow(c,x,560,380,0xFF9A3C,.5*l);sh(c,rr(x-8,560,16,110),0x5A3519,4);sh(c,rr(x-26,545,52,24,4),0x7A7F90,4)
        if l>.15:flame(c,x,548,1.05*l,t)
    for i in range(3):sh(c,rr(540-300-i*50,1220+i*44,600+i*100,46,4),[0x6A6480,0x5D5872,0x524D66][i],5)
def s_throne(c,t,d,Q):
    k=Q('cadeira');al=Q('alguém');c.save();cam(c,1.0+.75*ez(t,k-1.5,d),540,lerp(900,960,ez(t,k-1.5,d)))
    thr_bg(c,t,.8);cached(c,'gold2',lambda q:(vase(q,120,1420,1.1),vase(q,965,1420,1.2),idol(q,40,1330,1),idol(q,1050,1330,1)))
    v=ez(t,k-1.4,k-.2)
    c.drawPath(poly([(440,-200),(640,-200),(860,1330),(220,1330)]),lin((0,0),(0,1300),[(0xDCE8FF,.42*v),(0xDCE8FF,.05*v)]))
    with T(c,540,1225):
        dk=skia.Paint(ColorFilter=skia.ColorFilters.Blend(col(0x06070F,.8),skia.BlendMode.kSrcATop));c.saveLayer(None,dk);throne(c)
        r=ez(t,al-.3,al+.3)
        if r>0:
            c.saveLayerAlpha(None,int(r*255));elias_sit(c,0,0);c.restore()
        c.restore()
    for i,(x,kk) in enumerate(((210,ANA),(880,LEO))):man(c,x,1560,1.5,kk,back=1,t=t,seed=i,pack=1)
    c.restore();vign(c,.85,r=1150)
def s_elias(c,t,d,Q):
    p=Q('preservado');c.save();cam(c,1.95+.5*ez(t,0,d),540,lerp(905,830,ez(t,0,d)));thr_bg(c,t)
    glow(c,540,800,520,0xBFD4FF,.25)
    with T(c,540,1225):throne(c);elias_sit(c,0,0)
    l=1-ez(t,0,.5)
    c.drawRect(skia.Rect.MakeLTRB(-600,-600,1700,2400),F(0x05060C,.85*l))
    drops(c,t,26,250,830,400,1250,0xFFFFFF,.5,.05,2.2,7,1);c.restore();vign(c,.75)
def teamphoto(c,w=640,h=760):
    sh(c,rr(-w/2-34,-h/2-34,w+68,h+150,6),0xF7F1E2,6);c.save();c.clipRect(skia.Rect.MakeXYWH(-w/2,-h/2,w,h))
    c.save();k=w/1080*1.08;c.translate(0,-h/2-40);c.scale(k,k);c.translate(-540,-200);_teamphoto(c);c.restore()
    c.drawRect(skia.Rect.MakeXYWH(-w/2,-h/2,w,h),F(0xC98A3A,.2));c.restore();c.drawRect(skia.Rect.MakeXYWH(-w/2,-h/2,w,h),S(INK,5))
def _teamphoto(c):
    c.translate(0,0);waterfall_bg(c,.4,.95)
    for i,(x,k) in enumerate(((270,LEO),(540,LEAD),(810,ANA))):man(c,x,1500,1.75,k,t=0,seed=i,mouth='smile',la=(-46,40),ra=(46,40))
def s_photo(c,t,d,Q):
    a=Q('mãos')-.5;f=ez(t,Q('fotografia')-.2,Q('fotografia')+.5)
    c.save();cam(c,2.0+1.2*ez(t,a-.3,a+1.2),540,lerp(830,960,ez(t,a-.3,a+1.2)));thr_bg(c,t)
    with T(c,540,1225):throne(c);elias_sit(c,0,1)
    c.restore();vign(c,.8)
    if f>0:
        c.drawRect(skia.Rect.MakeWH(W,H),F(0x05060C,.72*f));glow(c,540,800,800,0xFFE0A0,.3*f);z=1+.12*ez(t,Q('tirada')-.5,d)
        with T(c,540,lerp(1000,800,f),lerp(.2,1.12,f)*z,lerp(-20,-3,f)+math.sin(t*1.3)*.8):
            teamphoto(c)
            for q in(-1,1):sh(c,smooth([(q*420,330),(q*330,300),(q*270,330),(q*262,372),(q*330,400),(q*440,420)],True),0xC9CDBB,6);limb(c,smooth([(q*430,375),(q*520,430),(q*640,560)]),70,ELI['shirt'])
        vign(c,.5)
def s_photoback(c,t,d,Q):
    full(c,F(0x10131D));
    c.save();cam(c,1.0+.14*ez(t,0,d),540,820)
    cached(c,'cave',cave);c.drawRect(skia.Rect.MakeLTRB(-600,-600,1700,2400),F(0x05060C,.7));glow(c,540,800,800,0xFFE0A0,.3)
    u=ez(t,.15,.8);a=math.cos(u*math.pi);c.save();c.translate(540,800);c.rotate(-3+5*u);c.scale(max(.03,abs(a))*1.12,1.12)
    if u<.5:teamphoto(c)
    else:
        sh(c,rr(-354,-414,708,910,6),0xE9DCBC,6)
        for x,y,r in((-250,-300,70),(230,360,90)):c.drawCircle(x,y,r,S(0x9A7B45,8,.3))
        for i in range(4):c.drawLine(-280,-40+i*120,280,-40+i*120,S(0x9A8A66,3,.4))
        w=Q('“Vocês');z=Q('demoraram');hand(c,'Vocês',-30,-60,210,0x7A1414,ez(t,w-.1,w+.4));hand(c,'demoraram.',0,150,150,0x7A1414,ez(t,z-.1,z+.7))
    c.restore();c.restore();fl=.12*math.sin(t*23)*math.sin(t*7);c.drawRect(skia.Rect.MakeWH(W,H),F(0,max(0,fl)));vign(c,.75)
def s_final(c,t,d,Q):
    co=Q('Comenta');z=ez(t,1,co);e=co+2.55;c.save()
    c1=t>co-.15
    if not c1:cam(c,1.0+.35*z,540,900)
    else:cam(c,2.3+.9*ez(t,co,d-.6),540,lerp(800,775,ez(t,co,d)))
    l=1 if t<e-.35 else .1
    thr_bg(c,t,l);
    with T(c,540,1225):throne(c);elias_sit(c,t>e,1)
    if not c1:
        g=int(t/1.4)
        for i,(x,k) in enumerate(((170,ANA),(385,LEAD),(890,LEO))):
            man(c,x,1600,1.6,k,t=t,seed=i,look=[1,1,-1][i] if (g+i)%2 else [-.4,1,.4][i],mouth='sad' if i!=1 else 'o',brow=-1,eyes=2,pack=0,la=(-24,-10) if i==0 else(-34,72),ra=(20,-10) if i==0 else(34,72))
    c.restore();vign(c,.8)
    if t>e-.35:c.drawRect(skia.Rect.MakeWH(W,H),F(0x05060C,.45 if t>e else .93))
    if t>d-.35:c.drawRect(skia.Rect.MakeWH(W,H),F(0))
