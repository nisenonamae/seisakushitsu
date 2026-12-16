import sys,math,subprocess,numpy as np,cv2
src=open('/tmp/w/clip4/mk.py').read();exec(src[:src.index("FL=comps(")])
i=src.index("def blend(dst,src,al,ox,oy):");j=src.index("POP,OAK,APPLE,MILL,CHURCH");exec(src[i:j])
def cells(name):
    im=load(name);out=[];CW=384;CH=1024/3
    for r in range(3):
        for c in range(4):
            o,al=keyG(im[int(r*CH):int((r+1)*CH),c*CW:(c+1)*CW].copy());m=cv2.dilate((al>0.3).astype(np.uint8),np.ones((7,7),np.uint8));n,lab,st,_=cv2.connectedComponentsWithStats(m)
            k=1+np.argmax(st[1:,4]);al=al*(lab==k);ys,xs=np.where(al>0.05);out.append((o[ys.min():ys.max()+1,xs.min():xs.max()+1].copy(),al[ys.min():ys.max()+1,xs.min():xs.max()+1].astype(np.float32)))
    return out
def eye(sp):
    o,a=sp;m=((o.max(axis=2)<70)&(a>0.8)).astype(np.uint8);n,lab,st,cen=cv2.connectedComponentsWithStats(m)
    if n<2:return (o.shape[1]*0.8,o.shape[0]*0.3)
    k=1+np.argmax(st[1:,4]);return tuple(cen[k])
def feet(sp):
    a=sp[1];ys=np.where(a.max(axis=1)>0.5)[0];yb=ys.max();xs=np.where(a[yb-6:yb+1].max(axis=0)>0.5)[0];return (float(xs.mean()),float(yb))
LD=cells('q_land.png');FL=cells('q_flap.png');ID0=cells('q_idle.png')
kI=LD[11][0].shape[0]/ID0[0][0].shape[0];ID=[(cv2.resize(o,None,fx=kI,fy=kI,interpolation=cv2.INTER_AREA),cv2.resize(a,None,fx=kI,fy=kI,interpolation=cv2.INTER_AREA)) for o,a in ID0];print('idle scale',kI)
LE=[eye(s) for s in LD];FE=[eye(s) for s in FL];LF=[feet(s) for s in LD];IF=[feet(s) for s in ID];NA=6
# 槍・雲・手前
mo,ma=keyG(load('q_misc.png'));CLD=comps(mo,ma,minA=3000,band=(0,340));SPR=comps(mo,ma,minA=1500,band=(340,545))[0];FGr=comps(mo,ma,minA=2500,band=(545,1024));print('clouds',len(CLD),'fg',len(FGr))
FG=[(cv2.GaussianBlur(o,(0,0),2.2),cv2.GaussianBlur(a,(0,0),2.2)) for o,a in FGr]
SPW,SPH=SPR[0].shape[1],SPR[0].shape[0];PX=int(SPW*0.45);SP_B=(SPR[0][:,:PX].copy(),SPR[1][:,:PX].copy());SP_T=(SPR[0][:,PX:].copy(),SPR[1][:,PX:].copy())
S=1.5;HB=LD[11][0].shape[0];SPK=HB*1.25/SPW;ANG=36
def spear(fr,nx,ny,part,sc=S,ang=ANG):
    if part==0: put(fr,SP_B,nx,ny,SPK*sc,(PX,SPH/2),rot=ang)
    else: put(fr,SP_T,nx,ny,SPK*sc,(0,SPH/2),rot=ang)
# 奥・中・地面
FAR=cv2.resize(load('q_far.png'),(2200,1467),interpolation=cv2.INTER_CUBIC)
po,pa=keyM(load('q_parts.png'));po=load('q_parts.png');pa=cv2.GaussianBlur(cv2.erode((pa>0.5).astype(np.float32),np.ones((5,5),np.uint8)),(0,0),0.8);PT=comps(po,pa,minA=3000,rows=2);print('parts',len(PT),[p[0].shape[:2] for p in PT]);HOUSE,TOWER,BLADE,TREE1,TREE2,TREE3=PT[:6]
def tintp(sp,col,k): return (cv2.addWeighted(sp[0],1-k,np.full_like(sp[0],col),k,0),sp[1])
SKYC=FAR[700,5].astype(int);TOWER=tintp(TOWER,SKYC,0.35);BLADE=tintp(BLADE,SKYC,0.35)
go,ga=keyM(load('q_ground.png'));go=load('q_ground.png');ga=(ga>0.5).astype(np.float32);ga=np.maximum.accumulate(ga,axis=0);ga=cv2.GaussianBlur(cv2.erode(ga,np.ones((3,3),np.uint8)),(0,0),0.8);GRO=cv2.resize(go,(2800,1867),interpolation=cv2.INTER_CUBIC);GRA=cv2.resize(ga,(2800,1867),interpolation=cv2.INTER_LINEAR)
GYOFF=-350
FPS=30;GX,GY=1750,890
T0=0.8;TF=T0+2.4                                    # 羽ばたきで飛ぶ
DUR=[0.27,0.17,0.13,0.13,0.13,0.13, 0.13,0.13,0.13,0.13,0.13]
TS=[TF];[TS.append(TS[-1]+d) for d in DUR];T_TD=TS[NA];T_ST=TS[11]
# 立ってからのしぐさ：(コマ, 秒)
IDLE=[(0,0.9),(1,0.13),(2,0.1),(3,0.1),(4,0.9),(3,0.25),(5,0.1),(6,0.5),(7,0.1),(6,0.6),(8,0.1),(9,0.1),(10,0.2),(9,0.08),(10,0.2),(11,0.1),(8,0.1),(0,0.5),(7,0.1),(0,0.6),(1,0.13),(2,0.1),(3,0.1),(4,1.1),(5,0.12),(6,2.0)]
TI=[T_ST+0.25];[TI.append(TI[-1]+d) for _,d in IDLE];T2=TI[-1]
EX=GX+(LE[NA-1][0]-LF[NA-1][0])*S;EY=GY-12+(LE[NA-1][1]-LF[NA-1][1])*S
def path(t):
    u=min((t-T0)/(TS[NA]-T0),1);return -200+(EX+200)*(1-(1-u)**1.35), 330+50*math.sin(u*2.6)+(EY-330)*(u**2.4)
def cam(t):
    k=ease((t-T0-0.2)/(T_TD-T0+0.6));c=20+560*k
    v=t-TI[0]
    c+= -35*ease((v-1.0)/0.5)*(1-ease((v-2.6)/0.6)) -35*ease((TI[20]-T_ST-0.25<v)*(v-(TI[20]-TI[0]))/0.5)*(1-ease((v-(TI[24]-TI[0]))/0.6))   # 振り向くと、カメラも少し後ろへ
    return c
rng=np.random.RandomState(5);DUST=[(rng.uniform(-70,70),rng.uniform(.6,1.2),rng.uniform(12,26),rng.choice([-1,1])) for _ in range(7)]
def frame(t):
    c=cam(t);fr=np.ascontiguousarray(FAR[300:1380,int(30+c*0.10):int(30+c*0.10)+1920]).copy()
    sw=lambda p,amp=0.012,T=3.3:amp*math.sin(2*math.pi*t/T+p)
    for sp,(x,y,sc,v) in zip(CLD,((500,60,1.25,10),(1700,170,0.9,16),(2600,40,1.05,13))):     # 雲：流れる＋視差0.06
        put(fr,sp,(x-v*t-c*0.06)%3300-500+sp[0].shape[1]*sc/2,y+sp[0].shape[0]*sc,sc)
    # 風車（視差0.22・羽根が回る）
    wx=1330-c*0.22;wy=515;ws=0.40;put(fr,TOWER,wx,wy,ws)
    o,a,pad=xform(BLADE,ws*0.95,rot=t*38,anchor=(BLADE[0].shape[1]/2,BLADE[0].shape[0]/2));blend(fr,o,a,int(wx-pad),int(wy-TOWER[0].shape[0]*ws*0.78-pad))
    # 奥の木（視差0.45）
    for i,(sp,x,sc) in enumerate(((TREE2,2050,0.42),(TREE1,2560,0.5))): put(fr,tintp(sp,SKYC,0.3),x-c*0.45,598,sc,shear=sw(i*2.1,0.008))
    # 地面（視差1.0）
    gx=int(60+c*1.0);G=GRO[-GYOFF:-GYOFF+1080,gx:gx+1920];A=GRA[-GYOFF:-GYOFF+1080,gx:gx+1920,None];fr[:]=(G*A+fr*(1-A)).astype(np.uint8)
    # 家と木（視差0.85・木はゆれる）
    for i,(sp,x,sc) in enumerate(((TREE1,330,1.0),(TREE2,1120,0.95),(TREE3,2330,0.9))):
        shadow(fr,x-c*0.85+40*sc,646,150*sc,12,0.25,col=(60,20,30));put(fr,sp,x-c*0.85,650,sc,shear=sw(i*1.7))
    shadow(fr,760-c*0.85+30,648,260,14,0.25,col=(60,20,30));put(fr,HOUSE,760-c*0.85,652,0.78)
    # 鳥（視差1.0）
    if t>=T0:
        if t<TF:
            n=int((t-T0)*FPS);k=n%12;ph=2*math.pi*k/12;x,y=path(t);y+=-8*math.sin(ph+0.4);e=FE[k];sp=FL[k];nx,ny=x-30*S,y+24*S;h=GY-y
            shadow(fr,x-c-60+h*0.15,GY+8,130,12,0.12,col=(60,20,30));spear(fr,nx-c,ny,0);put(fr,sp,x-c,y,S,e);spear(fr,nx-c,ny,1)
        elif t<TI[0]:
            k=max(i for i in range(12) if t>=TS[i]);sp=LD[k]
            if k<NA:
                x,y=path(t);g=k/(NA-1);nx,ny=x+(-30+6*g)*S,y+(24+22*g)*S;h=max(0,EY-y);q=np.clip(1-h/450,0,1)
                shadow(fr,x-c-60+h*0.15,GY+8,130*(1.2-0.2*q),13,0.12+0.35*q*q,col=(60,20,30));spear(fr,nx-c,ny,0);put(fr,sp,x-c,y,S,LE[k]);spear(fr,nx-c,ny,1)
            else:
                sy=1-0.05*math.sin(math.pi*min((t-TS[6])/0.3,1)) if k<8 else 1.0
                nx=GX+(LE[k][0]-24-LF[k][0])*S;ny=GY+(LE[k][1]+46-LF[k][1])*S*sy
                shadow(fr,GX-c-10,GY+8,125,14,0.5,col=(60,20,30));spear(fr,nx-c,ny,0);put(fr,sp,GX-c,GY,S,LF[k],sy=sy);spear(fr,nx-c,ny,1)
        else:
            j=min(max(i for i in range(len(IDLE)) if t>=TI[i]),len(IDLE)-1);k=IDLE[j][0];sp=ID[k];v=t-TI[0];br=1+0.012*math.sin(2*math.pi*v/2.4)
            e0=eye(ID[0]);nx=GX+(e0[0]-24-IF[0][0])*S;ny=GY+(e0[1]+46-IF[0][1])*S*br;ang=ANG+1.2*math.sin(2*math.pi*v/2.4)+(4 if k in (9,10,11) else 0)
            shadow(fr,GX-c-10,GY+8,125,14,0.5,col=(60,20,30));spear(fr,nx-c,ny,0,ang=ang);put(fr,sp,GX-c,GY,S,IF[k],sy=br);spear(fr,nx-c,ny,1,ang=ang)
        d=t-T_TD
        if 0<d<1.1:
            for ox,sp_,r0,sd in DUST:
                q=eout(d/(0.9*sp_));al=(1-q)*0.55
                if al>0.03:
                    r=int(r0*(0.4+0.8*q));lay=np.zeros((2*r+4,2*r+4),np.float32);cv2.circle(lay,(r+2,r+2),r,1,-1,cv2.LINE_AA)
                    cc=np.empty(lay.shape+(3,),np.uint8);cc[:]=(170,90,120);blend(fr,cc,lay*al,int(GX-c+ox+sd*90*q-r),int(GY-6-46*q*sp_+30*q*q-r))
    # 手前の影絵（視差1.7・ゆれる）
    for i,(k,x,y,sc,fl) in enumerate(((0,120,1230,1.15,1),(1,700,1250,0.9,1),(2,1250,1290,0.95,1),(3,3080,1330,1.1,1),(1,3420,1260,1.0,-1),(2,2620,1330,0.8,-1))):
        put(fr,FG[k],x-c*1.7,y,sc,shear=sw(i*1.3,0.03,2.7),sx=fl)
    # カメラの寄り（立ってから、鳥へゆっくり）
    z=1+0.30*ease((t-T_ST-0.2)/2.2);d=t-T_TD;cy=540
    if 0<d<0.3: cy+=6*math.exp(-d*14)*math.cos(d*60)
    if z>1.001 or cy!=540:
        cx=960+(GX-c-960+40)*ease((t-T_ST-0.2)/2.2);cyy=cy+(GY-190-540)*ease((t-T_ST-0.2)/2.2);vw,vh=1920/z,1080/z;cx=min(max(cx,vw/2),1920-vw/2);cyy=min(max(cyy,vh/2),1080-vh/2)
        fr=cv2.warpAffine(fr,np.float32([[z,0,960-cx*z],[0,z,540-cyy*z]]),(1920,1080),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    text(fr,90,60,'1822年 春',ease((t-0.2)/0.5)*(1-ease((t-T_ST)/0.6)))
    return fr
if len(sys.argv)>2:
    T=[float(v) for v in sys.argv[2:]];im=[cv2.resize(frame(v),(800,450)) for v in T];cv2.imwrite('still.jpg',np.vstack([np.hstack(im[:3]),np.hstack(im[3:6])]));print('T2',T2,'T_ST',T_ST,TI[:8]);sys.exit()
ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r',str(FPS),'-i','-','-c:v','libx264','-crf','19','-pix_fmt','yuv420p',sys.argv[1]],stdin=subprocess.PIPE)
for i in range(int(T2*FPS)): ff.stdin.write(frame(i/FPS).tobytes())
ff.stdin.close();ff.wait()
