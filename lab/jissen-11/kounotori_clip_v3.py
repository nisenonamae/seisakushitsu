import numpy as np,cv2,subprocess,math,sys
from PIL import Image,ImageDraw,ImageFont
A='/tmp/w/ai/'
def key(im):
    b,g,r=[im[...,i].astype(np.float32) for i in range(3)]
    gn=g-np.maximum(r,b);a=np.clip(1-(gn-25)/60,0,1);a=cv2.erode(a,np.ones((3,3),np.uint8));a=cv2.GaussianBlur(a,(0,0),0.7);a[a<0.05]=0
    o=im.copy();o[...,1]=np.where(a<0.98,np.minimum(g,np.maximum(r,b)+10),g).astype(np.uint8);return o,a
def sprites(path,rows):
    im=cv2.imread(path)[...,:3];o,a=key(im);n,lab,st,cen=cv2.connectedComponentsWithStats((a>0.3).astype(np.uint8))
    ids=[i for i in range(1,n) if st[i,4]>6000]
    ids=sorted(ids,key=lambda i:(int(cen[i][1]//(im.shape[0]/rows)),st[i,0]));out=[]
    for i in ids:
        m=cv2.dilate((lab==i).astype(np.uint8),np.ones((5,5),np.uint8)).astype(np.float32)
        ys,xs=np.where(m>0);x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
        out.append((o[y0:y1,x0:x1].copy(),(a*m)[y0:y1,x0:x1].copy()))
    return out
FL=sprites(A+'flap8.png',2);LD=sprites(A+'land4.png',1);print(len(FL),len(LD),[s[0].shape[:2] for s in LD])
def beak(sp):   # くちばしの先（いちばん右の点）
    a=sp[1];xs=np.where(a.max(axis=0)>0.5)[0];x=xs.max();y=int(np.mean(np.where(a[:,x-2:x+1].max(axis=1)>0.5)[0]));return x,y
FB=[beak(s) for s in FL]
def feet(sp):
    a=sp[1];ys=np.where(a.max(axis=1)>0.5)[0];yb=ys.max();xs=np.where(a[yb-6:yb+1].max(axis=0)>0.5)[0];return int(xs.mean()),yb
LF=[feet(s) for s in LD]
def eye(sp):    # 黒い目（頭のあたりの小さな黒）
    o,a=sp;bx,by=beak(sp) if sp is not LD[3] else (None,None)
    return None
# ---- 背景
bg=cv2.resize(cv2.imread(A+'bg06.png')[...,:3],(1936,1080),interpolation=cv2.INTER_CUBIC)[:,8:1928]
B,G,R=[bg[...,i].astype(int) for i in range(3)]
cl=((R>175)&(B>225)).astype(np.uint8);cl[520:]=0
n,cl_lab,cst,_=cv2.connectedComponentsWithStats(cl);cids=sorted([i for i in range(1,n) if cst[i,4]>3000],key=lambda i:-cst[i,4])
base=bg.copy();cld=cv2.dilate(cl,np.ones((11,11),np.uint8))
for y in range(540):
    if cld[y].any(): base[y,cld[y]>0]=np.median(bg[y,1500:1900],axis=0)
CL=[cv2.GaussianBlur((cl_lab==i).astype(np.float32),(0,0),1.2) for i in cids[:2]]
sky=np.median(bg[60:200,1300:1900].reshape(-1,3),axis=0)
# 木：上のほうだけゆらす
TY0,TY1,TX1=400,790,700
roi=bg[TY0:TY1,:TX1];rb,rg,rr=[roi[...,i].astype(int) for i in range(3)]
tree=((rg>rr+12)&(rg<125)&(rb<75)).astype(np.uint8);tree=cv2.morphologyEx(tree,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
treeA=cv2.GaussianBlur(tree.astype(np.float32),(0,0),0.8)
front=((tree==0)&~((rb>200)&(rr<170))).astype(np.float32)   # 家など（木の手前）
base[TY0:TY1,:TX1][(cv2.dilate(tree,np.ones((5,5),np.uint8))>0)&(np.arange(TY0,TY1)[:,None]<735)]=sky
tyy,txx=np.mgrid[0:TY1-TY0,0:TX1].astype(np.float32);tw=np.clip((735-TY0-tyy)/260,0,1)**1.4
def blend(dst,src,al,ox,oy):
    h,w=src.shape[:2];X0,Y0=max(ox,0),max(oy,0);X1,Y1=min(ox+w,dst.shape[1]),min(oy+h,dst.shape[0])
    if X1<=X0 or Y1<=Y0:return
    S=src[Y0-oy:Y1-oy,X0-ox:X1-ox].astype(np.float32);Al=al[Y0-oy:Y1-oy,X0-ox:X1-ox]
    if Al.ndim==2:Al=Al[...,None]
    dst[Y0:Y1,X0:X1]=(S*Al+dst[Y0:Y1,X0:X1].astype(np.float32)*(1-Al)).astype(np.uint8)
def xform(sp,sc,rot=0,sx=1,sy=1,shear=0,anchor=None):
    o,a=sp;h,w=o.shape[:2];ax,ay=anchor if anchor else (w/2,h)
    c,s=math.cos(math.radians(rot)),math.sin(math.radians(rot))
    M=np.array([[sc*sx*c,-(sc*sy*s)+shear*sc,0],[sc*sx*s,sc*sy*c,0]],np.float32)
    pad=int(max(w,h)*sc*0.75)+20;M[0,2]=pad-(M[0,0]*ax+M[0,1]*ay);M[1,2]=pad-(M[1,0]*ax+M[1,1]*ay)
    size=(2*pad,2*pad);it=cv2.INTER_AREA if sc<0.8 else cv2.INTER_LINEAR
    return cv2.warpAffine(o,M,size,flags=it,borderMode=cv2.BORDER_REPLICATE),cv2.warpAffine(a,M,size,flags=it),pad
def put(dst,sp,x,y,sc,anchor,**k):
    o,a,pad=xform(sp,sc,anchor=anchor,**k);blend(dst,o,a,int(x-pad),int(y-pad))
def shadow(dst,x,y,rx,ry,al):
    if al<=0:return
    lay=np.zeros((int(ry*2+8),int(rx*2+8)),np.float32);cv2.ellipse(lay,(lay.shape[1]//2,lay.shape[0]//2),(int(rx),int(ry)),0,0,360,1,-1,cv2.LINE_AA)
    col=np.empty(lay.shape+(3,),np.uint8);col[:]=(38,62,52);blend(dst,col,lay*al,int(x-lay.shape[1]/2),int(y-lay.shape[0]/2))
ease=lambda u:(lambda v:v*v*(3-2*v))(min(max(u,0),1))
eout=lambda u:1-(1-min(max(u,0),1))**3
font=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',56,index=0)
def text(fr,x,y,s,al,col=(255,255,255),sh=(30,70,100)):
    if al<=0:return
    im=Image.fromarray(fr[y:y+90,x:x+420][...,::-1].copy());d=ImageDraw.Draw(im,'RGBA');d.text((7,9),s,font=font,fill=sh+(int(110*al),));d.text((4,6),s,font=font,fill=col+(int(255*al),));fr[y:y+90,x:x+420]=np.array(im.convert('RGB'))[...,::-1]
FPS=30;GX,GY=1330,930          # 足の着く所
CYC=[0,1,2,6,5,4,4,5,6,2,1];FD=0.05
T_GL,T_FL,T_TD,T_HF,T_ST=2.55,3.25,3.75,4.05,4.45;T1=7.1;T2=11.6
def path(t):                   # くちばしの先の道（降りる直前まで）
    u=t/T_FL;x=-120+(GX+150+120)*(1-(1-u)**1.7);y=250+90*math.sin(u*2.2)+(GY-640-250)*(u**2.2);return x,y
rng=np.random.RandomState(4);DUST=[(rng.uniform(-70,70),rng.uniform(.6,1.2),rng.uniform(16,34),rng.choice([-1,1])) for _ in range(7)]
def wide(t):
    fr=base.copy()
    for i,(lay,sp) in enumerate(zip(CL,(7,13))):
        dx=int(-sp*t);blend(fr,np.roll(bg,dx,axis=1)[:540],np.roll(lay,dx,axis=1)[:540],0,0)
    # 木のゆれ
    mx=(txx-5.5*tw*np.sin(2*np.pi*t/3.2+txx/110)).astype(np.float32)
    blend(fr,cv2.remap(roi,mx,tyy,cv2.INTER_LINEAR),cv2.remap(treeA,mx,tyy,cv2.INTER_LINEAR),0,TY0);blend(fr,roi,front*(1-treeA>0.5),0,TY0)
    grow=0.62+0.38*ease(t/T_FL)
    if t<T_FL:
        bx,by=path(t);h=GY-by;sh=np.clip(1-h/700,0,1)
        shadow(fr,bx-150*grow+h*0.25,GY+6,150*grow*(1.25-0.3*sh),15*(1.2-0.3*sh),0.10+0.32*sh**2)
        if t<T_GL:
            ph=(t/FD)%len(CYC);k=CYC[int(ph)];w=(ph/len(CYC))*2*math.pi;bob=-9*math.sin(w+0.6);pit=-3+2.5*math.sin(w)
        else:
            k=2;g=(t-T_GL);bob=3*math.sin(g*5);pit=-2+6*ease(g/(T_FL-T_GL))
        put(fr,FL[k],bx,by+bob,1.3*grow,FB[k],rot=-pit)
    else:
        if t<T_TD:      # 翼を立ててブレーキ
            u=(t-T_FL)/(T_TD-T_FL);e=ease(u);x=GX-80+80*e;y=GY-200+200*e*e
            shadow(fr,x,GY+6,180,18,0.3+0.12*e);put(fr,LD[0],x,y,1.12,LF[0],rot=8*(1-e))
        elif t<T_HF:    # 脚がついて沈む
            u=(t-T_TD)/(T_HF-T_TD);sq=1-0.07*math.sin(math.pi*min(u*1.3,1))
            shadow(fr,GX,GY+6,185,19,0.44);put(fr,LD[1],GX,GY,1.12,LF[1],sy=sq,sx=1+(1-sq)*0.5)
        elif t<T_ST:    # 翼を半分たたむ
            u=(t-T_HF)/(T_ST-T_HF);shadow(fr,GX,GY+6,170,18,0.44);put(fr,LD[2],GX,GY,1.12,LF[2],sy=1+0.03*math.sin(math.pi*u))
        else:
            v=t-T_ST;sq=1-0.035*math.exp(-v*6)*math.cos(v*15)+0.004*math.sin(2*math.pi*v/2.7)
            shadow(fr,GX,GY+6,150,17,0.44);sp=LD[3]
            put(fr,sp,GX,GY,1.12,LF[3],sy=sq,shear=0.012*math.sin(2*math.pi*v/3.4)*min(v,1))
        d=t-T_TD        # 土ぼこり
        if 0<d<1.1:
            for ox,sp_,r0,sd in DUST:
                k=eout(d/(0.9*sp_));al=(1-k)*0.6
                if al>0.03:
                    r=int(r0*(0.4+0.8*k));lay=np.zeros((2*r+4,2*r+4),np.float32);cv2.circle(lay,(r+2,r+2),r,1,-1,cv2.LINE_AA)
                    col=np.empty(lay.shape+(3,),np.uint8);col[:]=(150,178,200);blend(fr,col,lay*al,int(GX+ox+sd*90*k-r),int(GY-8-46*k*sp_+30*k*k-r))
    # カメラ：鳥を少し追い、着地で小さくゆれ、最後に首へ飛びこむ
    z=1+0.07*ease((t-1.2)/2.6);cx=960+90*ease((t-1.2)/2.6);cy=540+40*ease((t-1.2)/2.6)
    d=t-T_TD
    if 0<d<0.3: cy+=7*math.exp(-d*14)*math.cos(d*60)
    k=ease((t-(T1-0.6))/0.6)
    if k>0: z=z+2.0*k*k;cx=cx+(GX+35-cx)*k;cy=cy+(GY-420-cy)*k
    vw,vh=1920/z,1080/z;cx=min(max(cx,vw/2),1920-vw/2);cy=min(max(cy,vh/2),1080-vh/2)
    M=np.float32([[z,0,960-cx*z],[0,z,540-cy*z]]);fr=cv2.warpAffine(fr,M,(1920,1080),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    text(fr,90,70,'1822年 春',ease((t-0.4)/0.5)*(1-ease((t-5.0)/0.6)))
    return fr
# ---- 寄りの場面（立つ姿を大きく）
CS=3.2;so,sa=LD[3];BIG=(cv2.bilateralFilter(cv2.resize(so,None,fx=CS,fy=CS,interpolation=cv2.INTER_CUBIC),7,40,5),cv2.resize(sa,None,fx=CS,fy=CS,interpolation=cv2.INTER_CUBIC))
b_,g_,r_=[so[...,i].astype(int) for i in range(3)];brown=(r_>g_+12)&(g_>b_+12)&(r_>90)&(r_<200)&(sa>0.8);brown[int(so.shape[0]*0.55):]=False
grey=(abs(r_-g_)<22)&(abs(g_-b_)<22)&(r_>90)&(r_<190)&(sa>0.8);grey[int(so.shape[0]*0.6):]=False;grey[:, :int(so.shape[1]*0.6)]=False
by_,bx_=np.where(brown);gy_,gx_=np.where(grey)
E0=np.array([bx_.min(),by_[bx_.argmin()]],float);E1=np.array([gx_.max(),gy_[gx_.argmax()]],float)
blk=(np.maximum(np.maximum(r_,g_),b_)<70)&(sa>0.8);blk[int(so.shape[0]*0.3):]=False;blk[:, :int(so.shape[1]*0.5)]=False
ey,ex=np.where(blk);EYE=(int(ex.mean()),int(ey.mean())) if len(ex) else None;print('spear',E0,E1,'eye',EYE)
bigbg=cv2.resize(bg,None,fx=1.6,fy=1.6,interpolation=cv2.INTER_LINEAR);bigcl=[cv2.resize(c,None,fx=1.6,fy=1.6) for c in CL]
def close(t):
    fr=np.empty((1080,1920,3),np.uint8);fr[:]=sky
    for lay,sp in zip(bigcl,(16,30)):
        dx=int(-sp*t-200);blend(fr,np.roll(bigbg,dx,axis=1)[40:1120,500:2420],np.roll(lay,dx,axis=1)[40:1120,500:2420],0,0)
    ox,oy=430,200;br=1+0.006*math.sin(2*math.pi*t/2.7);sp=BIG
    if EYE and (1.9<t<2.02 or 3.6<t<3.7):
        o=BIG[0].copy();cv2.ellipse(o,(int(EYE[0]*CS),int(EYE[1]*CS)),(int(8*CS),int(6*CS)),0,0,360,(250,250,250),-1,cv2.LINE_AA);sp=(o,BIG[1])
    h=int(BIG[0].shape[0]*br);blend(fr,cv2.resize(sp[0],(BIG[0].shape[1],h)),cv2.resize(sp[1],(BIG[0].shape[1],h)),ox,oy-(h-BIG[0].shape[0]))
    e0=np.array([ox,oy])+E0*CS;e1=np.array([ox,oy])+E1*CS;dv=(e1-e0)/np.linalg.norm(e1-e0);nv=np.array([-dv[1],dv[0]])
    k=eout((t-0.8)/0.45)
    if k>0:
        for p in (e0-dv*6,e1+dv*6): cv2.line(fr,tuple((p-nv*38*k).astype(int)),tuple((p+nv*38*k).astype(int)),(60,50,40),7,cv2.LINE_AA)
        text(fr,int(e0[0]-330),int(e0[1]+70),'75センチ',ease((t-1.1)/0.4),(50,40,35),(255,255,255))
    return fr
ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r',str(FPS),'-i','-','-c:v','libx264','-crf','19','-pix_fmt','yuv420p',sys.argv[1]],stdin=subprocess.PIPE)
keep=[];prev=None
for i in range(int(T2*FPS)):
    t=i/FPS;fr=wide(t) if t<T1 else close(t-T1)
    if T1<=t<T1+0.2 and prev is not None:
        a=(t-T1)/0.2;fr=cv2.addWeighted(prev,1-a,fr,a,0)
    if t<T1: prev=fr
    ff.stdin.write(fr.tobytes())
    if i in (20,55,85,100,108,116,128,150,205,270): keep.append(cv2.resize(fr,(640,360)))
ff.stdin.close();ff.wait();cv2.imwrite('sheet.jpg',np.vstack([np.hstack(keep[:5]),np.hstack(keep[5:10])]))
