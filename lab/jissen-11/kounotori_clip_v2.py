import numpy as np,cv2,subprocess,math,sys
from PIL import Image,ImageDraw,ImageFont
A='/tmp/w/ai/'
def key(im):
    b,g,r=[im[...,i].astype(np.float32) for i in range(3)]
    gn=g-np.maximum(r,b);a=np.clip(1-(gn-25)/60,0,1);a=cv2.erode(a,np.ones((3,3),np.uint8));a=cv2.GaussianBlur(a,(0,0),0.7);a[a<0.05]=0
    o=im.copy();o[...,1]=np.where(a<0.98,np.minimum(g,np.maximum(r,b)+10),g).astype(np.uint8);return o,a
def crop(o,a,m):
    ys,xs=np.where(m);x0,x1,y0,y1=max(xs.min()-4,0),xs.max()+5,max(ys.min()-4,0),ys.max()+5
    aa=(a*m)[y0:y1,x0:x1];return o[y0:y1,x0:x1].copy(),aa.copy()
# ---- 飛ぶ姿3つ
f=cv2.imread(A+'fly3.png')[...,:3];fo,fa=key(f)
n,lab,st,_=cv2.connectedComponentsWithStats((fa>0.3).astype(np.uint8));ids=sorted([i for i in range(1,n) if st[i,4]>8000],key=lambda i:st[i,0])
FLY=[crop(fo,fa,cv2.dilate((lab==i).astype(np.uint8),np.ones((5,5),np.uint8)).astype(np.float32)) for i in ids];print('fly',[s[0].shape for s in FLY])
# ---- 立つ姿：穂先を右下へ付け替える（飛ぶ姿と向きをそろえる）
s=cv2.imread(A+'stand.png')[...,:3];b,g,r=[s[...,i].astype(int) for i in range(3)]
mx=np.maximum(np.maximum(r,g),b);mn=np.minimum(np.minimum(r,g),b)
tip=((mx-mn<30)&(mn>90)&(mn<200));tip[:, :540]=False;tip[:, 660:]=False;tip[160:]=False
tip=cv2.dilate(tip.astype(np.uint8),np.ones((5,5),np.uint8))>0
tipE=cv2.dilate(tip.astype(np.uint8),np.ones((9,9),np.uint8))>0
brown=(r>g+12)&(g>b+12)&(r>90)&(r<190)&(g-np.maximum(r,b)<0)
brown[:, :600]=False;brown[400:]=False;brown[:, 960:]=False
ty,tx=np.where(tip);by_,bx_=np.where(brown)
p_tip=np.array([tx.min(),ty.min()],float);p_end=np.array([bx_.max(),by_.max()],float);M=(p_tip+p_end)/2
R=cv2.getRotationMatrix2D((float(M[0]),float(M[1])),180,1.0)
rot=cv2.warpAffine(s,R,(s.shape[1],s.shape[0]));rm=cv2.warpAffine(tip.astype(np.uint8),R,(s.shape[1],s.shape[0]))>0
GB=np.median(s[:40,:40].reshape(-1,3),axis=0).astype(np.uint8);s2=s.copy();s2[tipE]=GB;s2[rm]=rot[rm]
d=(p_end-p_tip)/np.linalg.norm(p_end-p_tip);cut=p_tip+d*78
cv2.circle(s2,(int(cut[0]),int(cut[1])),6,(int(np.median(s[brown][:,0])),int(np.median(s[brown][:,1])),int(np.median(s[brown][:,2]))),-1,cv2.LINE_AA)
cv2.imwrite('stand_fixed.png',s2)
so,sa=key(s2);n2,l2,st2,_=cv2.connectedComponentsWithStats((sa>0.3).astype(np.uint8));bi=1+int(np.argmax(st2[1:,4]));mk_=cv2.dilate((l2==bi).astype(np.uint8),np.ones((5,5),np.uint8)).astype(np.float32)
ST=crop(so,sa,mk_);print('stand',ST[0].shape)
ys,xs=np.where(mk_>0);SX0,SY0=max(xs.min()-4,0),max(ys.min()-4,0)
EYE=(775-SX0,110-SY0)
# ---- 背景：雲を層に分ける
bg=cv2.resize(cv2.imread(A+'bg06.png')[...,:3],(1936,1080),interpolation=cv2.INTER_CUBIC)[:,8:1928]
B,G,Rr=[bg[...,i].astype(int) for i in range(3)]
cl=((Rr>175)&(B>225)).astype(np.uint8);cl[520:]=0;cld=cv2.dilate(cl,np.ones((11,11),np.uint8))
base=bg.copy()
for y in range(540):
    if cld[y].any(): base[y,cld[y]>0]=np.median(bg[y,1500:1900],axis=0)
CLA=cv2.GaussianBlur(cl.astype(np.float32),(0,0),1.2)
def blend(dst,src,al,ox,oy):
    h,w=src.shape[:2];X0,Y0=max(ox,0),max(oy,0);X1,Y1=min(ox+w,dst.shape[1]),min(oy+h,dst.shape[0])
    if X1<=X0 or Y1<=Y0:return
    S=src[Y0-oy:Y1-oy,X0-ox:X1-ox].astype(np.float32);Al=al[Y0-oy:Y1-oy,X0-ox:X1-ox][...,None]
    dst[Y0:Y1,X0:X1]=(S*Al+dst[Y0:Y1,X0:X1].astype(np.float32)*(1-Al)).astype(np.uint8)
def put(dst,spr,cx,by,sc,sy=1.0,rot=0):
    o,a=spr;w=max(2,int(o.shape[1]*sc));h=max(2,int(o.shape[0]*sc*sy))
    it=cv2.INTER_AREA if sc<1 else cv2.INTER_CUBIC
    o2=cv2.resize(o,(w,h),interpolation=it);a2=cv2.resize(a,(w,h),interpolation=it)
    if rot:
        Mx=cv2.getRotationMatrix2D((w/2,h/2),rot,1);o2=cv2.warpAffine(o2,Mx,(w,h),borderMode=cv2.BORDER_REPLICATE);a2=cv2.warpAffine(a2,Mx,(w,h))
    blend(dst,o2,a2,int(cx-w/2),int(by-h))
ease=lambda u:(lambda v:v*v*(3-2*v))(min(max(u,0),1))
eout=lambda u:1-(1-min(max(u,0),1))**3
font=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',58,index=0)
def text(fr,x,y,s,al,col=(255,255,255)):
    if al<=0:return
    im=Image.fromarray(fr[y:y+90,x:x+420][...,::-1].copy());d=ImageDraw.Draw(im,'RGBA');d.text((7,9),s,font=font,fill=(30,60,90,int(120*al)));d.text((4,6),s,font=font,fill=col+(int(255*al),));fr[y:y+90,x:x+420]=np.array(im.convert('RGB'))[...,::-1]
FPS=30;T1=6.3;T2=11.0
LAND=(1340,925)   # 足の着く所
def wide(t):
    fr=base.copy();dx=int(-10*t);blend(fr,np.roll(bg,dx,axis=1),np.roll(CLA,dx,axis=1),0,0)
    text(fr,90,70,'1822年 春',ease((t-0.5)/0.5)*(1-ease((t-5.2)/0.5)))
    t_land=3.6;t_stand=4.25
    if t<t_land:
        u=eout(t/t_land);x=-260+(LAND[0]-90+260)*u;y=150+(LAND[1]-330-150)*(u**1.6);sc=0.55+0.25*u
        ph=(t/0.30)%2;k=0 if ph<1 else 1;bob=10*math.sin(math.pi*(t/0.30))
        sh=ease((t-2.2)/1.4);
        if sh>0: cv2.ellipse(fr,(int(x+60),LAND[1]-2),(int(120*sh),int(14*sh)),0,0,360,(58,120,84),-1,cv2.LINE_AA)
        put(fr,FLY[k],x,y+FLY[k][0].shape[0]*sc/2+bob,sc,rot=-4*(1-u))
    elif t<t_stand:
        u=ease((t-t_land)/(t_stand-t_land));x=LAND[0]-90+70*u;y=LAND[1]-330+250*u
        cv2.ellipse(fr,(LAND[0],LAND[1]-2),(130,15),0,0,360,(58,120,84),-1,cv2.LINE_AA)
        put(fr,FLY[2],x,y+FLY[2][0].shape[0]*0.82/2+40*u,0.82,rot=6*(1-u))
    else:
        v=t-t_stand;sq=1-0.06*math.exp(-v*7)*math.cos(v*16)+0.004*math.sin(2*math.pi*v/2.6)
        cv2.ellipse(fr,(LAND[0],LAND[1]-2),(130,15),0,0,360,(58,120,84),-1,cv2.LINE_AA)
        spr=ST
        if 0.9<v<1.0:
            o=ST[0].copy();cv2.ellipse(o,EYE,(15,11),0,0,360,(250,250,250),-1,cv2.LINE_AA);spr=(o,ST[1])
        put(fr,spr,LAND[0]+10,LAND[1]+6,0.72,sy=sq)
    k=ease((t-(T1-0.55))/0.55)
    if k>0:   # 首へ飛びこむ
        z=1+2.2*k*k;cx=960+(LAND[0]+40-960)*k;cy=540+(LAND[1]-430-540)*k
        Mx=np.float32([[z,0,960-cx*z],[0,z,540-cy*z]]);fr=cv2.warpAffine(fr,Mx,(1920,1080),borderMode=cv2.BORDER_REPLICATE)
        if k>0.5: fr=cv2.addWeighted(fr,1-(k-0.5)*1.2,np.full_like(fr,255),(k-0.5)*1.2,0)
    return fr
# 寄りの場面：立つ姿を大きく
CS=1.9;skyc=np.median(bg[100:300,1500:1900].reshape(-1,3),axis=0)
BIG=(cv2.resize(ST[0],None,fx=CS,fy=CS,interpolation=cv2.INTER_CUBIC),cv2.resize(ST[1],None,fx=CS,fy=CS,interpolation=cv2.INTER_CUBIC))
BIG=(cv2.bilateralFilter(BIG[0],7,40,5),BIG[1])
def w2c(px,py,ox,oy): return ox+(px-SX0)*CS,oy+(py-SY0)*CS
def close(t):
    fr=np.empty((1080,1920,3),np.uint8);fr[:]=skyc
    big=cv2.resize(bg,None,fx=1.5,fy=1.5,interpolation=cv2.INTER_LINEAR);dx=int(-22*t)
    blend(fr,np.roll(big,dx,axis=1)[60:1140,300:2220],np.roll(cv2.resize(CLA,None,fx=1.5,fy=1.5),dx,axis=1)[60:1140,300:2220],0,0)
    ox,oy=420,70
    br=1+0.006*math.sin(2*math.pi*t/2.6);spr=BIG
    if 1.6<t<1.72 or 3.5<t<3.6:
        o=BIG[0].copy();cv2.ellipse(o,(int(EYE[0]*CS),int(EYE[1]*CS)),(34,26),0,0,360,(250,250,250),-1,cv2.LINE_AA);spr=(o,BIG[1])
    h=int(BIG[0].shape[0]*br);o2=cv2.resize(spr[0],(BIG[0].shape[1],h));a2=cv2.resize(spr[1],(BIG[0].shape[1],h))
    blend(fr,o2,a2,ox,oy-(h-BIG[0].shape[0]))
    e0=np.array(w2c(*(cut),ox,oy));e1=np.array(w2c(*(p_end+d*8),ox,oy));dv=(e1-e0)/np.linalg.norm(e1-e0);nv=np.array([-dv[1],dv[0]])
    k=eout((t-0.9)/0.5)
    if k>0:
        for p in (e0,e1): cv2.line(fr,tuple((p-nv*40*k).astype(int)),tuple((p+nv*40*k).astype(int)),(60,50,40),7,cv2.LINE_AA)
        text(fr,int(e0[0]-360),int(e0[1]+30),'75センチ',ease((t-1.3)/0.4),(50,40,35))
    a=1-ease(t/0.25)
    if a>0: fr=cv2.addWeighted(fr,1-a,np.full_like(fr,255),a,0)
    return fr
ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r',str(FPS),'-i','-','-c:v','libx264','-crf','19','-pix_fmt','yuv420p',sys.argv[1]],stdin=subprocess.PIPE)
keep=[]
for i in range(int(T2*FPS)):
    t=i/FPS;fr=wide(t) if t<T1 else close(t-T1);ff.stdin.write(fr.tobytes())
    if i in (15,60,100,118,140,175,200,270): keep.append(cv2.resize(fr,(640,360)))
ff.stdin.close();ff.wait();cv2.imwrite('sheet.jpg',np.vstack([np.hstack(keep[:4]),np.hstack(keep[4:8])]))
