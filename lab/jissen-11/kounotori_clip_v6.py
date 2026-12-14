import numpy as np,cv2,subprocess,math,sys
from PIL import Image,ImageDraw,ImageFont
A='/tmp/w/ai/'
def keyG(im):
    b,g,r=[im[...,i].astype(np.float32) for i in range(3)]
    gn=g-np.maximum(r,b);a=np.clip(1-(gn-25)/60,0,1);a=cv2.erode(a,np.ones((3,3),np.uint8));a=cv2.GaussianBlur(a,(0,0),0.7);a[a<0.05]=0
    o=im.copy();o[...,1]=np.where(a<0.98,np.minimum(g,np.maximum(r,b)+10),g).astype(np.uint8);return o,a
def keyM(im):
    b,g,r=[im[...,i].astype(np.float32) for i in range(3)]
    m=np.minimum(r,b)-g;a=np.clip(1-(m-45)/70,0,1);a=cv2.erode(a,np.ones((3,3),np.uint8));a=cv2.GaussianBlur(a,(0,0),0.7);a[a<0.05]=0
    o=im.copy();edge=a<0.98;mx=g+18
    o[...,2]=np.where(edge,np.minimum(r,np.maximum(mx,b*0+g+18)),r).astype(np.uint8);o[...,0]=np.where(edge,np.minimum(b,mx),b).astype(np.uint8);return o,a
def comps(o,a,minA=2500,rows=1,band=None):
    m=(a>0.3).astype(np.uint8)
    if band: m[:band[0]]=0;m[band[1]:]=0
    m=cv2.dilate(m,np.ones((9,9),np.uint8))
    n,lab,st,cen=cv2.connectedComponentsWithStats(m);ids=[i for i in range(1,n) if st[i,4]>minA]
    H=(band[1]-band[0]) if band else o.shape[0];y0b=band[0] if band else 0
    ids=sorted(ids,key=lambda i:(int((cen[i][1]-y0b)//(H/rows)),st[i,0]));out=[]
    for i in ids:
        mm=(lab==i).astype(np.float32);ys,xs=np.where(mm>0);x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
        out.append((o[y0:y1,x0:x1].copy(),(a*mm)[y0:y1,x0:x1].copy()))
    return out
def load(p): return cv2.imread(A+p)[...,:3]
FL=comps(*keyG(load('flap8.png')),minA=6000,rows=2);LD=comps(*keyG(load('land4.png')),minA=6000)
def beak(sp):
    a=sp[1];xs=np.where(a.max(axis=0)>0.5)[0];x=xs.max();y=int(np.mean(np.where(a[:,x-2:x+1].max(axis=1)>0.5)[0]));return x,y
def feet(sp):
    a=sp[1];ys=np.where(a.max(axis=1)>0.5)[0];yb=ys.max();xs=np.where(a[yb-6:yb+1].max(axis=0)>0.5)[0];return int(xs.mean()),yb
TR=comps(*keyG(load('trans4.png')),minA=6000,rows=2);print('trans',len(TR))
FB=[beak(s) for s in FL];LF=[feet(s) for s in LD];TB=[beak(s) for s in TR];LB0=beak(LD[0])
def beaklen(sp):
    o,a=sp;b,g,r=[o[...,i].astype(int) for i in range(3)];m=((r>170)&(g<110)&(b<110)&(a>0.8)).astype(np.uint8);m[int(o.shape[0]*0.6):]=0
    n,lab,st,_=cv2.connectedComponentsWithStats(m);
    if n<2:return None
    i=1+int(np.argmax(st[1:,4]));ys,xs=np.where(lab==i);return float(np.hypot(xs.max()-xs.min(),ys.max()-ys.min()))
bf=np.median([v for v in (beaklen(s) for s in FL) if v]);bl=np.median([v for v in (beaklen(s) for s in LD) if v]);KF=1.35;print('beak fly',bf,'land',bl,'ratio',KF)
# 槍をそろえる：翼を上げたコマ(0〜2)にも、背中の上に出ている柄を足す
o3,a3=FL[3];b_,g_,r_=[o3[...,i].astype(int) for i in range(3)]
sh3=(r_>g_+12)&(g_>b_+12)&(r_>100)&(r_<205)&(a3>0.7);sh3[FB[3][1]-8:]=False;sh3[:, FB[3][0]-120:]=False
sh3=cv2.morphologyEx(sh3.astype(np.uint8),cv2.MORPH_OPEN,np.ones((2,2),np.uint8))>0
ys3,xs3=np.where(sh3);print('shaft px',len(xs3))
FL2=[]
for f,(o,a) in enumerate(FL):
    if f<3 and len(xs3):
        dx,dy=FB[f][0]-FB[3][0],FB[f][1]-FB[3][1];top=max(0,-(ys3.min()+dy)+4);left=max(0,-(xs3.min()+dx)+4)
        o=cv2.copyMakeBorder(o,top,0,left,0,cv2.BORDER_REPLICATE);a=cv2.copyMakeBorder(a,top,0,left,0,cv2.BORDER_CONSTANT,value=0)
        yy=ys3+dy+top;xx=xs3+dx+left;ok=(yy>=0)&(yy<o.shape[0])&(xx>=0)&(xx<o.shape[1])
        o[yy[ok],xx[ok]]=o3[ys3[ok],xs3[ok]];a[yy[ok],xx[ok]]=1;FB[f]=(FB[f][0]+left,FB[f][1]+top)
    FL2.append((o,a))
FL=FL2
# ---- 背景の部品
ho,ha=keyM(load('p_house.png'));hb,hg,hr=[ho[...,i].astype(int) for i in range(3)]
nest=np.zeros(ha.shape,bool);nest[215:325,590:775]=True;roofc=np.median(ho[150:200,650:760].reshape(-1,3),axis=0)
ho[nest&~((hr>hg+70)&(hr>150)&(hg<110))]=roofc
ys,xs=np.where(ha>0.3);HOUSE=(ho[ys.min():ys.max()+1,xs.min():xs.max()+1],ha[ys.min():ys.max()+1,xs.min():xs.max()+1])
AS=comps(*keyM(load('p_assets.png')),minA=3000);print('assets',len(AS),[s[0].shape[:2] for s in AS])
sf=load('p_sky_fg.png');so_,sa_=keyM(sf);CLD=comps(so_,sa_,minA=3000,band=(0,425));FG=comps(so_,sa_,minA=2500,band=(425,768));print('clouds',len(CLD),'fg',len(FG))
gr=load('p_ground.png');gb,gg,grr=[gr[...,i].astype(int) for i in range(3)];gy0=int(np.where(((np.minimum(grr,gb)-gg)<60).mean(axis=1)>0.9)[0].min())+2
HZ=640;GROUND=cv2.resize(gr[gy0:],(1920,1080-HZ),interpolation=cv2.INTER_CUBIC)
SKY=np.array((240,208,134),np.uint8);SKY2=np.array((244,224,172),np.uint8)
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
    pad=int((w+h)*sc*1.05)+20;M[0,2]=pad-(M[0,0]*ax+M[0,1]*ay);M[1,2]=pad-(M[1,0]*ax+M[1,1]*ay)
    it=cv2.INTER_AREA if sc<0.8 else cv2.INTER_LINEAR
    return cv2.warpAffine(o,M,(2*pad,2*pad),flags=it,borderMode=cv2.BORDER_REPLICATE),cv2.warpAffine(a,M,(2*pad,2*pad),flags=it),pad
def put(dst,sp,x,y,sc,anchor=None,tint=None,**k):
    o,a,pad=xform(sp,sc,anchor=anchor,**k)
    if tint is not None: o=cv2.addWeighted(o,1-tint[1],np.full_like(o,tint[0]),tint[1],0)
    blend(dst,o,a,int(x-pad),int(y-pad))
def shadow(dst,x,y,rx,ry,al,col=(40,58,46)):
    if al<=0:return
    lay=np.zeros((int(ry*2+8),int(rx*2+8)),np.float32);cv2.ellipse(lay,(lay.shape[1]//2,lay.shape[0]//2),(int(rx),int(ry)),0,0,360,1,-1,cv2.LINE_AA)
    c=np.empty(lay.shape+(3,),np.uint8);c[:]=col;blend(dst,c,lay*al,int(x-lay.shape[1]/2),int(y-lay.shape[0]/2))
ease=lambda u:(lambda v:v*v*(3-2*v))(min(max(u,0),1))
eout=lambda u:1-(1-min(max(u,0),1))**3
font=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',56,index=0)
def text(fr,x,y,s,al,col=(255,255,255),sh=(30,70,100)):
    if al<=0:return
    im=Image.fromarray(fr[y:y+90,x:x+420][...,::-1].copy());d=ImageDraw.Draw(im,'RGBA');d.text((7,9),s,font=font,fill=sh+(int(110*al),));d.text((4,6),s,font=font,fill=col+(int(255*al),));fr[y:y+90,x:x+420]=np.array(im.convert('RGB'))[...,::-1]
POP,OAK,APPLE,MILL,CHURCH=AS[0:3],AS[3],AS[4],AS[5],AS[6]
# 風車：羽根と台を分ける
mo,ma=MILL;mh,mw=ma.shape;hub=(int(mw*0.49),int(mh*0.40));tw=np.zeros((mh,mw),np.uint8)
cv2.fillPoly(tw,[np.array([(hub[0]-mw*0.13,hub[1]-mh*0.04),(hub[0]+mw*0.13,hub[1]-mh*0.04),(hub[0]+mw*0.27,mh),(hub[0]-mw*0.27,mh)],np.int32)],1)
TOWER=(mo,ma*tw);BLADE=(mo,ma*(1-tw))
FAR=(118,128,96)   # 遠くの森の色
rng=np.random.RandomState(7);FOREST=[(x,HZ-rng.randint(6,26),rng.randint(34,70)) for x in range(-40,1960,46)]
def scene(t,cam=True):
    fr=np.empty((1080,1920,3),np.uint8);fr[:]=SKY;fr[HZ-150:HZ]=SKY2
    # 雲（大きさで速さを変える）
    for sp,(x,y,sc,v) in zip(CLD,((120,230,1.0,5),(1330,50,0.8,9),(1700,150,0.7,14),(330,170,0.7,12),(1080,330,0.5,16))):
        put(fr,sp,(x-v*t)%2300-190+sp[0].shape[1]*sc/2,y+sp[0].shape[0]*sc,sc)
    # 遠景：森の帯・教会・風車（空の色を少し混ぜて遠くに見せる）
    for x,y,r in FOREST: cv2.circle(fr,(x,y),r,FAR,-1,cv2.LINE_AA)
    cv2.rectangle(fr,(0,HZ-22),(1920,HZ+2),FAR,-1)
    put(fr,CHURCH,1440,HZ+2,0.36,tint=(SKY2,0.30))
    put(fr,TOWER,1640,HZ+4,0.62,tint=(SKY2,0.25))
    o,a,pad=xform(BLADE,0.62,rot=t*26,anchor=hub);o=cv2.addWeighted(o,0.75,np.full_like(o,SKY2),0.25,0)
    hx=1640+(hub[0]-mw/2)*0.62;hy=HZ+4-(mh-hub[1])*0.62;blend(fr,o,a,int(hx-pad),int(hy-pad))
    fr[HZ:]=GROUND
    # 中景：並木・屋敷・木（影つき）
    sw=lambda p,amp=0.012:amp*math.sin(2*math.pi*t/3.3+p)
    for i,(sp,x,sc) in enumerate(((POP[1],110,1.25),(POP[0],250,1.2),(POP[2],760,1.15),(POP[0],880,0.95))):
        shadow(fr,x+70*sc,HZ+52,90*sc,10,0.30);put(fr,sp,x,HZ+56,sc,shear=sw(i*1.7))
    shadow(fr,640,HZ+96,330,16,0.28);put(fr,HOUSE,430,HZ+100,0.50)
    shadow(fr,1085,HZ+66,120,11,0.30);put(fr,OAK,1040,HZ+70,0.62,shear=sw(4.1,0.008))
    shadow(fr,1830,HZ+118,105,11,0.30);put(fr,APPLE,1780,HZ+122,0.74,shear=sw(2.2,0.01))
    return fr
def fore(fr,t,par=0):
    sw=lambda p,amp=0.03:amp*math.sin(2*math.pi*t/2.6+p)
    put(fr,FG[4],1640+par,1040,0.95)                       # 柵
    for i,(k,x,y,sc) in enumerate(((0,70,1120,1.7),(1,300,1110,1.25),(3,520,1100,1.1),(2,1800,1115,1.45),(3,1500,1105,0.9))):
        put(fr,FG[k],x+par*1.4,y,sc,shear=sw(i*1.3))
FPS=30;GX,GY=1290,905
CYC=[0,1,2,6,5,4,4,5,6,2,1];FD=0.042
T0=0.7;T_GL,T_FL,T_TD,T_HF,T_ST=T0+1.25,T0+2.05,T0+2.5,T0+2.8,T0+3.2;T_A,T_B=T_GL+0.34,T_GL+0.58;T1=T0+5.6;T2=T1+4.5
def path(t):
    u=(t-T0)/(T_FL-T0);ex=GX-80+(LB0[0]-LF[0][0])*BS;ey=GY-200+(LB0[1]-LF[0][1])*BS;x=-520+(ex+520)*(1-(1-u)**1.5);y=170+50*math.sin(u*2.4)+(ey-170)*(u**2.4);return x,y
DUST=[(rng.uniform(-70,70),rng.uniform(.6,1.2),rng.uniform(14,30),rng.choice([-1,1])) for _ in range(7)]
BS=0.95
def wide(t):
    fr=scene(t);grow=0.82+0.18*ease((t-T0)/(T_FL-T0))
    if t<T0: pass
    elif t<T_FL:
        bx,by=path(t);h=GY-by;sh=np.clip(1-h/700,0,1)
        shadow(fr,bx-130*grow+h*0.22,GY+6,150*grow*(1.25-0.3*sh),15*(1.2-0.3*sh),0.10+0.30*sh**2)
        if t<T_GL:
            ph=(t/FD)%len(CYC);k=CYC[int(ph)];w=(ph/len(CYC))*2*math.pi;bob=-9*math.sin(w+0.6);pit=-3+2.5*math.sin(w)
        elif t<T_A:      # 滑空（翼を水平に広げる）
            g=(t-T_GL)/(T_A-T_GL);put(fr,TR[0],bx,by+3*math.sin(g*4),BS*grow,TB[0],rot=-4*g);k=None
        elif t<T_B:      # 体が起き始め、脚が下がる
            g=(t-T_A)/(T_B-T_A);put(fr,TR[1],bx,by,BS*grow,TB[1],rot=-5*g);k=None
        else:            # 体が斜め、翼を後ろへ傾ける
            g=(t-T_B)/(T_FL-T_B);put(fr,TR[2],bx,by,BS*grow,TB[2],rot=-6*g);k=None
        if k is not None: put(fr,FL[k],bx,by+bob,KF*BS*grow,FB[k],rot=-pit)
    else:
        if t<T_TD:
            e=ease((t-T_FL)/(T_TD-T_FL));x=GX-80+80*e;y=GY-200+200*e*e;shadow(fr,x,GY+6,170,17,0.3+0.12*e);put(fr,LD[0],x,y,BS,LF[0],rot=8*(1-e))
        elif t<T_HF:
            u=(t-T_TD)/(T_HF-T_TD);sq=1-0.07*math.sin(math.pi*min(u*1.3,1));shadow(fr,GX,GY+6,175,18,0.44);put(fr,LD[1],GX,GY,BS,LF[1],sy=sq,sx=1+(1-sq)*0.5)
        elif t<T_ST:
            u=(t-T_HF)/(T_ST-T_HF);shadow(fr,GX,GY+6,160,17,0.44);put(fr,LD[2],GX,GY,BS,LF[2],sy=1+0.03*math.sin(math.pi*u))
        else:
            v=t-T_ST;sq=1-0.035*math.exp(-v*6)*math.cos(v*15)+0.004*math.sin(2*math.pi*v/2.7)
            shadow(fr,GX,GY+6,140,16,0.44);put(fr,LD[3],GX,GY,BS,LF[3],sy=sq,shear=0.012*math.sin(2*math.pi*v/3.4)*min(v,1))
        d=t-T_TD
        if 0<d<1.1:
            for ox,sp_,r0,sd in DUST:
                k=eout(d/(0.9*sp_));al=(1-k)*0.6
                if al>0.03:
                    r=int(r0*(0.4+0.8*k));lay=np.zeros((2*r+4,2*r+4),np.float32);cv2.circle(lay,(r+2,r+2),r,1,-1,cv2.LINE_AA)
                    c=np.empty(lay.shape+(3,),np.uint8);c[:]=(150,185,215);blend(fr,c,lay*al,int(GX+ox+sd*90*k-r),int(GY-8-46*k*sp_+30*k*k-r))
    ck=ease((t-T0-0.6)/1.8);z=1+0.06*ck;cx=960+70*ck;cy=540+30*ck
    fore(fr,t,par=-40*ck)
    d=t-T_TD
    if 0<d<0.3: cy+=7*math.exp(-d*14)*math.cos(d*60)
    k=ease((t-(T1-0.6))/0.6)
    if k>0: z=z+2.0*k*k;cx=cx+(GX+35-cx)*k;cy=cy+(GY-360-cy)*k
    vw,vh=1920/z,1080/z;cx=min(max(cx,vw/2),1920-vw/2);cy=min(max(cy,vh/2),1080-vh/2)
    M=np.float32([[z,0,960-cx*z],[0,z,540-cy*z]]);fr=cv2.warpAffine(fr,M,(1920,1080),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    text(fr,90,60,'1822年 春',ease((t-0.2)/0.5)*(1-ease((t-T_ST-0.4)/0.6)))
    return fr
CS=2.9;so,sa=LD[3];BIG=(cv2.bilateralFilter(cv2.resize(so,None,fx=CS,fy=CS,interpolation=cv2.INTER_CUBIC),7,40,5),cv2.resize(sa,None,fx=CS,fy=CS,interpolation=cv2.INTER_CUBIC))
b_,g_,r_=[so[...,i].astype(int) for i in range(3)];brown=(r_>g_+12)&(g_>b_+12)&(r_>90)&(r_<200)&(sa>0.8);brown[int(so.shape[0]*0.55):]=False
grey=(abs(r_-g_)<22)&(abs(g_-b_)<22)&(r_>90)&(r_<190)&(sa>0.8);grey[int(so.shape[0]*0.6):]=False;grey[:, :int(so.shape[1]*0.6)]=False
by_,bx_=np.where(brown);gy_,gx_=np.where(grey);E0=np.array([bx_.min(),by_[bx_.argmin()]],float);E1=np.array([gx_.max(),gy_[gx_.argmax()]],float)
blk=(np.maximum(np.maximum(r_,g_),b_)<70)&(sa>0.8);blk[int(so.shape[0]*0.3):]=False;blk[:, :int(so.shape[1]*0.5)]=False;ey,ex=np.where(blk);EYE=(int(ex.mean()),int(ey.mean()))
def close(t):
    fr=np.empty((1080,1920,3),np.uint8);fr[:]=SKY;fr[760:]=SKY2
    for sp,(x,y,sc,v) in zip(CLD,((-260,520,1.9,16),(1420,640,1.3,26),(60,90,1.0,34))):
        put(fr,sp,x-v*t+sp[0].shape[1]*sc/2,y+sp[0].shape[0]*sc,sc)
    ox,oy=470,170;br=1+0.006*math.sin(2*math.pi*t/2.7);sp=BIG
    if 1.9<t<2.02 or 3.6<t<3.7:
        o=BIG[0].copy();cv2.ellipse(o,(int(EYE[0]*CS),int(EYE[1]*CS)),(int(8*CS),int(6*CS)),0,0,360,(250,250,250),-1,cv2.LINE_AA);sp=(o,BIG[1])
    h=int(BIG[0].shape[0]*br);blend(fr,cv2.resize(sp[0],(BIG[0].shape[1],h)),cv2.resize(sp[1],(BIG[0].shape[1],h)),ox,oy-(h-BIG[0].shape[0]))
    e0=np.array([ox,oy])+E0*CS;e1=np.array([ox,oy])+E1*CS;dv=(e1-e0)/np.linalg.norm(e1-e0);nv=np.array([-dv[1],dv[0]])
    k=eout((t-0.8)/0.45)
    if k>0:
        for p in (e0-dv*6,e1+dv*6): cv2.line(fr,tuple((p-nv*38*k).astype(int)),tuple((p+nv*38*k).astype(int)),(60,50,40),7,cv2.LINE_AA)
        text(fr,int(e0[0]-330),int(e0[1]+60),'75センチ',ease((t-1.1)/0.4),(50,40,35),(255,255,255))
    return fr
if len(sys.argv)>2:
    cv2.imwrite('still.jpg',cv2.resize(wide(float(sys.argv[2])),(1280,720)));sys.exit()
ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r',str(FPS),'-i','-','-c:v','libx264','-crf','19','-pix_fmt','yuv420p',sys.argv[1]],stdin=subprocess.PIPE)
keep=[];prev=None
for i in range(int(T2*FPS)):
    t=i/FPS;fr=wide(t) if t<T1 else close(t-T1)
    if T1<=t<T1+0.2 and prev is not None: a=(t-T1)/0.2;fr=cv2.addWeighted(prev,1-a,fr,a,0)
    if t<T1: prev=fr
    ff.stdin.write(fr.tobytes())
    if i in (50,60,66,72,78,84,92,100): keep.append(cv2.resize(fr,(640,360)))
ff.stdin.close();ff.wait();cv2.imwrite('sheet.jpg',np.vstack([np.hstack(keep[:4]),np.hstack(keep[4:8])]))
