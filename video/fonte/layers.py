import cv2,numpy as np
im=cv2.imread('art.png');m=cv2.imread('mask.png',0);h,w=im.shape[:2]
L=im.mean(2);near=cv2.dilate((m>100).astype('u1'),np.ones((45,45)))>0
q=np.zeros(m.shape,bool);q[397:575,298:545]=1;q&=near&(L<78)
q2=np.zeros(m.shape,bool);q2[492:560,840:965]=1;q2&=(cv2.dilate((m>100).astype('u1'),np.ones((41,41)))>0)&(im[...,0].astype(int)-im[...,2]>14)
add=cv2.morphologyEx((q|q2).astype('u1'),cv2.MORPH_OPEN,np.ones((2,2)))
n,l,st,_=cv2.connectedComponentsWithStats((add|(m>150)).astype('u1'))
add=add*(l==0).astype('u1')*0+add*np.isin(l,[i for i in range(1,n) if st[i,4]>20000]).astype('u1')
P=[[(145,1585),(165,1560),(225,1547),(245,1525),(328,1530),(330,1606),(150,1600)],[(440,1555),(520,1550),(533,1600),(530,1656),(423,1656),(430,1600)],[(640,1545),(725,1545),(765,1590),(798,1620),(798,1656),(623,1656),(626,1590)],[(865,1545),(930,1525),(985,1565),(1045,1590),(1043,1620),(862,1622)]]
shoe=np.zeros(m.shape,'u1')
for p in P:cv2.fillPoly(shoe,[(np.array(p)*1.16).astype(int)],1)
shoe=cv2.morphologyEx((shoe>0)&((L<112)&(im[...,2].astype(int)-im[...,1]<62)),cv2.MORPH_CLOSE,np.ones((9,9))) if 0 else cv2.morphologyEx(((shoe>0)&(L<112)&(im[...,2].astype(int)-im[...,1]<62)).astype('u1'),cv2.MORPH_CLOSE,np.ones((9,9)))
shoe=cv2.morphologyEx(shoe,cv2.MORPH_OPEN,np.ones((7,7)));add|=shoe
__P=[]
for p in P:
    z_=np.zeros(m.shape,'u1');cv2.fillPoly(z_,[(np.array(p)*1.16).astype(int)],1);m=np.where((z_>0)&(shoe==0)&(np.arange(m.shape[0])[:,None]>1800),0,m).astype('u1')
m=np.maximum(m,cv2.GaussianBlur(add*255,(0,0),1.1))
hole=np.zeros(m.shape,'u1');hole[850:945,555:598]=(L[850:945,555:598]>125)
m=(m*(1-cv2.GaussianBlur(cv2.dilate(hole,np.ones((3,3))).astype('f4'),(0,0),1))).astype('u1')
b,g,r=[im[...,i].astype(int) for i in range(3)]
# title: red outline, plus dark areas enclosed by it
red=((r>140)&(g<75)&(b<95)&(r-b>75)).astype('u1');red[430:]=0;red[:40]=0;red[:,:105]=0;red[:,1190:]=0
red=cv2.morphologyEx(red,cv2.MORPH_CLOSE,np.ones((7,7)))
n,l,st,_=cv2.connectedComponentsWithStats((1-red).astype('u1'),connectivity=4)
t=red.copy()
for i in range(1,n):
    q=l==i
    if st[i,4]<150 or (st[i,4]<100000 and im[q].mean()<45): t[q]=1
z=np.zeros_like(t);z[55:400,640:845]=1;t|=((im.mean(2)<60)&(z>0)).astype('u1')
t=cv2.morphologyEx(t,cv2.MORPH_CLOSE,np.ones((5,5)))
n,l,st,_=cv2.connectedComponentsWithStats(t)
for i in range(1,n):
    if st[i,4]<2500:t[l==i]=0
t=cv2.morphologyEx(t,cv2.MORPH_OPEN,np.ones((3,3)));t=cv2.dilate(t,np.ones((3,3)))
ta=cv2.GaussianBlur(t*255,(0,0),1.3)
cv2.imwrite('title.png',np.dstack([im,ta])[:440])
def soft(s,ms):
    f=cv2.inpaint(s,ms,5,cv2.INPAINT_TELEA).astype('f4')
    keep=f.copy()
    d=cv2.distanceTransform(ms,cv2.DIST_L2,5)
    for sg in (3,7,14):
        bl=cv2.GaussianBlur(f,(0,0),sg);k=np.clip(d/(sg*1.2),0,1)[...,None];f=f*(1-k)+bl*k
    return np.where(ms[...,None]>0,f,keep).clip(0,255).astype('u1')
def fill(a,mask,sc=4):
    s=cv2.resize(a,(w//sc,h//sc),interpolation=cv2.INTER_AREA);ms=(cv2.resize(mask,(w//sc,h//sc),interpolation=cv2.INTER_AREA)>0).astype('u1')
    f=cv2.resize(cv2.inpaint(s,ms,5,cv2.INPAINT_TELEA) if 0 else soft(s,ms),(w,h),interpolation=cv2.INTER_CUBIC)
    k=cv2.GaussianBlur((mask>0).astype('f4'),(0,0),2)[...,None];return (a*(1-k)+f*k).astype('u1')
cm=cv2.dilate(((m>5)*255).astype('u1'),np.ones((31,31)));tm=cv2.dilate(t*255,np.ones((19,19)))
bg=fill(im,cv2.max(cm,tm));cv2.imwrite('bg.png',bg)
# clean fg: pull edge colours from inside so no pink fringe
a=np.clip((m/255.-.08)/.8,0,1);a[1780:]=np.maximum(a[1780:],0)
cv2.imwrite('fg.png',np.dstack([im,(a*255).astype('u1')]))
g0=np.zeros_like(im);g0[:]=(0,160,0);tt=ta[...,None]/255.
cv2.imwrite('chk2.png',cv2.resize(np.hstack([bg,(im*tt+g0*(1-tt)).astype('u1')]),None,fx=.6,fy=.6))
