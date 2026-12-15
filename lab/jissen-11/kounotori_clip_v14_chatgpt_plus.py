import sys,math,subprocess,numpy as np,cv2
src=open('/tmp/w/clip4/mk.py').read()
exec(src[:src.index("FL=comps(")]);exec(src[src.index("# ---- 背景の部品"):src.index("FPS=30;GX,GY")])
def cells(name):
    im=load(name);out=[];CW=384;CH=1024/3
    for r in range(3):
        for c in range(4):
            o,al=keyG(im[int(r*CH):int((r+1)*CH),c*CW:(c+1)*CW].copy());m=cv2.morphologyEx((al>0.5).astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8));n,lab,st,_=cv2.connectedComponentsWithStats(m)
            k=1+np.argmax(st[1:,4]);al=al*(lab==k);ys,xs=np.where(al>0.05);out.append((o[ys.min():ys.max()+1,xs.min():xs.max()+1].copy(),al[ys.min():ys.max()+1,xs.min():xs.max()+1].astype(np.float32)))
    return out
LD=cells('p_land.png');FLA=cells('p_flap.png');NA=5;LAST=11;print(len(LD),len(FLA))
KF=1.0;FL=[(cv2.resize(o,None,fx=KF,fy=KF,interpolation=cv2.INTER_CUBIC),cv2.resize(a_,None,fx=KF,fy=KF,interpolation=cv2.INTER_CUBIC)) for o,a_ in FLA];NF=len(FL)
def beak(sp):
    o,a=sp;b,g,r=[o[...,i].astype(int) for i in range(3)];m=(r>150)&(g<125)&(b<115)&(r>g+60)&(a>0.6);m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    xs=np.where(m.max(axis=0)>0)[0];x=xs.max();return int(x),int(np.mean(np.where(m[:,x-3:x+1].max(axis=1)>0)[0]))
def feet(sp):
    a=sp[1];ys=np.where(a.max(axis=1)>0.5)[0];yb=ys.max();xs=np.where(a[yb-6:yb+1].max(axis=0)>0.5)[0];return int(xs.mean()),int(yb)
def run_center(line,g):
    idx=np.where(line>0.5)[0]
    if len(idx)==0:return g
    runs=np.split(idx,np.where(np.diff(idx)>1)[0]+1);r=min(runs,key=lambda r:0 if r[0]<=g<=r[-1] else min(abs(r[0]-g),abs(r[-1]-g)));c=(r[0]+r[-1])/2;return c if (len(r)<60 and abs(c-g)<=14) else g
def neck_old(sp,bk,off,horiz):
    a=sp[1];x=int(np.clip(bk[0]+off[0],0,a.shape[1]-1));y=int(np.clip(bk[1]+off[1],0,a.shape[0]-1))
    return (x,run_center(a[:,x],y)) if horiz else (run_center(a[y],x),y)
neck=lambda sp,bk,off,h:(bk[0]+off[0],bk[1]+off[1])
FB=[beak(s) for s in FL];LB=[beak(s) for s in LD];LF=[feet(s) for s in LD]
FN=[neck(s,b,(-100,2),True) for s,b in zip(FL,FB)]
NOFF=[(-95,2),(-92,14),(-88,16),(-84,16),(-82,18),(-80,18),(-80,18),(-80,20),(-80,22),(-78,26),(-78,30),(-78,32)];HZN=()
LN=[neck(s,b,o,i in HZN) for i,(s,b,o) in enumerate(zip(LD,LB,NOFF))];print('neck',FN[0],LN)
so_,sa_=keyG(load('p_big.png'));so_=cv2.rotate(so_[:,1150:],cv2.ROTATE_90_CLOCKWISE);sa_=cv2.rotate(sa_[:,1150:],cv2.ROTATE_90_CLOCKWISE);ys,xs=np.where(sa_>0.5);so_,sa_=so_[ys.min():ys.max()+1,xs.min():xs.max()+1],sa_[ys.min():ys.max()+1,xs.min():xs.max()+1]
SPW=so_.shape[1];SPH=so_.shape[0];PX=int(SPW*0.42);SPK=200/SPW        # 槍の長さ＝シートの中で150（体との比で約75センチ）
SP_B=(so_[:,:PX].copy(),sa_[:,:PX].copy());SP_T=(so_[:,PX:].copy(),sa_[:,PX:].copy());ANG=38
def spear_back(fr,nx,ny,sc,ang=ANG): put(fr,SP_B,nx,ny,SPK*sc,(PX,SPH/2),rot=ang)
def spear_front(fr,nx,ny,sc,ang=ANG): put(fr,SP_T,nx,ny,SPK*sc,(0,SPH/2),rot=ang)
PL=cv2.resize(load('p_bg.png')[100:964],(1920,1080),interpolation=cv2.INTER_CUBIC)
WHITE=np.full((1080,1920,3),255,np.uint8);CLD=[]
def scene(t,cam=True): return PL.copy()
def fore(fr,t,par=0): pass
col=cv2.resize(load('p_bg.png')[0:440,880:895].mean(axis=1,keepdims=True).astype(np.uint8),(1,1080),interpolation=cv2.INTER_LINEAR);SKYC=np.repeat(col,1920,axis=1)
FPS=30;GX,GY=1300,930;S=1.38
T0=0.6;T_GL=T0+1.5
DUR=[0.23,0.17,0.17,0.17,0.17, 0.13,0.13,0.13,0.13,0.13,0.17]      # 着地の各コマの長さ（最後のコマは立ち続ける）
TS=[T_GL];[TS.append(TS[-1]+d) for d in DUR];T_TD=TS[NA];T_ST=TS[LAST];T1=T_ST+2.2;T2=T1+4.6
EX=GX+(LB[NA-1][0]-LF[NA-1][0])*S;EY=GY-10+(LB[NA-1][1]-LF[NA-1][1])*S                    # 着く寸前のくちばしの位置
def path(t):
    u=min((t-T0)/(TS[NA]-T0),1);return -380+(EX+380)*(1-(1-u)**1.5), 150+45*math.sin(u*2.5)+(EY-150)*(u**2.3)
def draw_land(fr,k,t,al=1.0):
    sp=LD[k] if al>=1 else (LD[k][0],LD[k][1]*al)
    if k<NA:
        x,y=path(t);nx=x+(LN[k][0]-LB[k][0])*S;ny=y+(LN[k][1]-LB[k][1])*S
        if al>=1: spear_back(fr,nx,ny,S)
        put(fr,sp,x,y,S,LB[k])
        if al>=1: spear_front(fr,nx,ny,S)
    else:
        k=k;sy=1.0
        pass
        if k==LAST: v=t-T_ST;sy=1-0.02*math.exp(-v*6)*math.cos(v*15)+0.004*math.sin(2*math.pi*v/2.7)
        nx=GX+(LN[k][0]-LF[k][0])*S;ny=GY+(LN[k][1]-LF[k][1])*S*sy
        if al>=1: spear_back(fr,nx,ny,S)
        put(fr,sp,GX,GY,S,LF[k],sy=sy)
        if al>=1: spear_front(fr,nx,ny,S)
rng=np.random.RandomState(7);DUST=[(rng.uniform(-70,70),rng.uniform(.6,1.2),rng.uniform(12,26),rng.choice([-1,1])) for _ in range(7)]
def wide(t):
    fr=scene(t)
    if T0<=t<T_GL:
        n=int(round((t-T_GL)*FPS));k=(5+n)%NF;ph=2*math.pi*((n%NF)/NF);x,y=path(t);h=GY-y-150;y+=-7*math.sin(ph+0.4);nx=x+(FN[k][0]-FB[k][0])*S;ny=y+(FN[k][1]-FB[k][1])*S
        shadow(fr,x-170+h*0.2,GY+6,150,13,0.12,col=(60,25,20));spear_back(fr,nx,ny,S);put(fr,FL[k],x,y,S,FB[k]);spear_front(fr,nx,ny,S)
    elif t>=T_GL:
        k=max(i for i in range(LAST+1) if t>=TS[i]);x,y=path(t) if k<NA else (GX,GY);h=max(0,(EY-y))*1.0 if k<NA else 0;shq=np.clip(1-h/500,0,1)
        shadow(fr,(x-150 if k<NA else GX-10)+h*0.2,GY+6,150*(1.25-0.3*shq),15*(1.2-0.3*shq),0.12+0.4*shq**2,col=(60,25,20))
        draw_land(fr,k,t)
        d=t-T_TD
        if 0<d<1.1:
            for ox,sp_,r0,sd in DUST:
                q=eout(d/(0.9*sp_));al=(1-q)*0.6
                if al>0.03:
                    r=int(r0*(0.4+0.8*q));lay=np.zeros((2*r+4,2*r+4),np.float32);cv2.circle(lay,(r+2,r+2),r,1,-1,cv2.LINE_AA)
                    c=np.empty(lay.shape+(3,),np.uint8);c[:]=(150,100,90);blend(fr,c,lay*al,int(GX+ox+sd*90*q-r),int(GY-8-46*q*sp_+30*q*q-r))
    ck=ease((t-T0-0.6)/1.8);z=1+0.06*ck;cx=960+70*ck;cy=540+30*ck
    fore(fr,t,par=-40*ck)
    d=t-T_TD
    if 0<d<0.3: cy+=6*math.exp(-d*14)*math.cos(d*60)
    q=ease((t-(T1-0.6))/0.6)
    if q>0: z=z+2.0*q*q;cx=cx+(GX+40-cx)*q;cy=cy+(GY-300-cy)*q
    vw,vh=1920/z,1080/z;cx=min(max(cx,vw/2),1920-vw/2);cy=min(max(cy,vh/2),1080-vh/2)
    M=np.float32([[z,0,960-cx*z],[0,z,540-cy*z]]);fr=cv2.warpAffine(fr,M,(1920,1080),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    text(fr,90,60,'1822年 春',ease((t-0.2)/0.5)*(1-ease((t-T_ST-0.4)/0.6)))
    return fr
bo,ba=keyG(load('p_big.png'));bo,ba=bo[:,:1100],ba[:,:1100];ys,xs=np.where(ba>0.5);print('big bbox',xs.min(),xs.max(),ys.min(),ys.max());BK=0.95
BIGB=(cv2.resize(bo,None,fx=BK,fy=BK,interpolation=cv2.INTER_AREA),cv2.resize(ba,None,fx=BK,fy=BK,interpolation=cv2.INTER_AREA));_f=feet((bo,ba));BF=(_f[0]*BK,_f[1]*BK);BN=(785*BK,335*BK);CSP=(ys.max()-ys.min())/200.0*BK
def close(t):
    fr=SKYC.copy()
    br=1+0.006*math.sin(2*math.pi*t/2.7);fx,fy=900,1040
    nx=fx+(BN[0]-BF[0]);ny=fy+(BN[1]-BF[1])*br;ang=ANG+0.8*math.sin(2*math.pi*t/2.7)
    spear_back(fr,nx,ny,CSP,ang);put(fr,BIGB,fx,fy,1.0,BF,sy=br);spear_front(fr,nx,ny,CSP,ang)
    c,s_=math.cos(math.radians(ang)),math.sin(math.radians(ang));dv=np.array([c,s_]);nv=np.array([-s_,c]);L=SPW*SPK*CSP
    e0=np.array([nx,ny])-dv*L*0.42;e1=np.array([nx,ny])+dv*L*0.58;q=eout((t-0.8)/0.45)
    if q>0:
        for p in (e0-dv*14,e1+dv*14): cv2.line(fr,tuple((p-nv*40*q).astype(int)),tuple((p+nv*40*q).astype(int)),(110,50,40),7,cv2.LINE_AA)
        text(fr,int(e0[0]-340),int(e0[1]-40),'75センチ',ease((t-1.1)/0.4),(255,255,255),(110,50,40))
    return fr
if len(sys.argv)>2:
    T=[float(v) for v in sys.argv[2:]];cv2.imwrite('still.jpg',np.hstack([cv2.resize(wide(v) if v<T1 else close(v-T1),(640,360)) for v in T]));sys.exit()
ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r',str(FPS),'-i','-','-c:v','libx264','-crf','19','-pix_fmt','yuv420p',sys.argv[1]],stdin=subprocess.PIPE)
prev=None
for i in range(int(T2*FPS)):
    t=i/FPS;fr=wide(t) if t<T1 else close(t-T1)
    if T1<=t<T1+0.2 and prev is not None: a=(t-T1)/0.2;fr=cv2.addWeighted(prev,1-a,fr,a,0)
    if t<T1: prev=fr
    ff.stdin.write(fr.tobytes())
ff.stdin.close();ff.wait()
