import sys,math,subprocess,numpy as np,cv2
src=open('/tmp/w/clip4/mk.py').read()
exec(src[:src.index("FL=comps(")]);exec(src[src.index("# ---- 背景の部品"):src.index("FPS=30;GX,GY")])
FLA=comps(*keyG(load('flap16n.png')),minA=5000,rows=4);LD=comps(*keyG(load('land12n.png')),minA=6000,rows=3);print(len(FLA),len(LD))
KF=1.09;FL=[(cv2.resize(FLA[i][0],None,fx=KF,fy=KF,interpolation=cv2.INTER_CUBIC),cv2.resize(FLA[i][1],None,fx=KF,fy=KF,interpolation=cv2.INTER_CUBIC)) for i in (0,1,2,3,4,5,7,9,10,11,12,13,14,15)];NF=len(FL)
def beak(sp):
    o,a=sp;b,g,r=[o[...,i].astype(int) for i in range(3)];m=(r>150)&(g<125)&(b<115)&(r>g+60)&(a>0.6);m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    xs=np.where(m.max(axis=0)>0)[0];x=xs.max();return int(x),int(np.mean(np.where(m[:,x-3:x+1].max(axis=1)>0)[0]))
def feet(sp):
    a=sp[1];ys=np.where(a.max(axis=1)>0.5)[0];yb=ys.max();xs=np.where(a[yb-6:yb+1].max(axis=0)>0.5)[0];return int(xs.mean()),int(yb)
def run_center(line,g):
    idx=np.where(line>0.5)[0]
    if len(idx)==0:return g
    runs=np.split(idx,np.where(np.diff(idx)>1)[0]+1);r=min(runs,key=lambda r:0 if r[0]<=g<=r[-1] else min(abs(r[0]-g),abs(r[-1]-g)));return (r[0]+r[-1])/2 if len(r)<70 else g
def neck(sp,bk,off,horiz):
    a=sp[1];x=int(np.clip(bk[0]+off[0],0,a.shape[1]-1));y=int(np.clip(bk[1]+off[1],0,a.shape[0]-1))
    return (x,run_center(a[:,x],y)) if horiz else (run_center(a[y],x),y)
FB=[beak(s) for s in FL];LB=[beak(s) for s in LD];LF=[feet(s) for s in LD]
FN=[neck(s,b,(-60,-4),True) for s,b in zip(FL,FB)]
NOFF=[(-73,-12),(-75,-9),(-49,6),(-52,0),(-50,0),(-50,0),(-50,0),(-47,4),(-45,4),(-45,4),(-40,10),(-36,55)]
LN=[neck(s,b,o,i<2) for i,(s,b,o) in enumerate(zip(LD,LB,NOFF))];print('neck',FN[0],LN)
so_,sa_=keyG(load('spear.png'));ys,xs=np.where(sa_>0.5);so_,sa_=so_[ys.min():ys.max()+1,xs.min():xs.max()+1],sa_[ys.min():ys.max()+1,xs.min():xs.max()+1]
SPW=so_.shape[1];SPH=so_.shape[0];PX=int(SPW*0.42);SPK=200/SPW        # 槍の長さ＝シートの中で150（体との比で約75センチ）
SP_B=(so_[:,:PX].copy(),sa_[:,:PX].copy());SP_T=(so_[:,PX:].copy(),sa_[:,PX:].copy());ANG=38
def spear_back(fr,nx,ny,sc,ang=ANG): put(fr,SP_B,nx,ny,SPK*sc,(PX,SPH/2),rot=ang)
def spear_front(fr,nx,ny,sc,ang=ANG): put(fr,SP_T,nx,ny,SPK*sc,(0,SPH/2),rot=ang)
FPS=30;GX,GY=1290,905;S=1.32
T0=0.6;T_GL=T0+1.5
DUR=[0.27,0.13,0.13,0.17,0.13,0.13, 0.17,0.20,0.20,0.23]      # 着地の各コマの長さ（最後のコマは立ち続ける）
TS=[T_GL];[TS.append(TS[-1]+d) for d in DUR];T_TD=TS[6];T_ST=TS[10];T1=T_ST+2.2;T2=T1+4.6
EX=GX+(LB[5][0]-LF[5][0])*S;EY=GY-14+(LB[5][1]-LF[5][1])*S                    # 着く寸前のくちばしの位置
def path(t):
    u=min((t-T0)/(TS[5]+DUR[5]-T0),1);return -380+(EX+380)*(1-(1-u)**1.5), 150+45*math.sin(u*2.5)+(EY-150)*(u**2.3)
def draw_land(fr,k,t,al=1.0):
    sp=LD[k] if al>=1 else (LD[k][0],LD[k][1]*al)
    if k<6:
        x,y=path(t);nx=x+(LN[k][0]-LB[k][0])*S;ny=y+(LN[k][1]-LB[k][1])*S
        if al>=1: spear_back(fr,nx,ny,S)
        put(fr,sp,x,y,S,LB[k])
        if al>=1: spear_front(fr,nx,ny,S)
    else:
        k=k;sy=1.0
        if k==6: sy=1-0.05*math.sin(math.pi*min((t-TS[6])/DUR[6],1))
        if k==10: v=t-T_ST;sy=1-0.02*math.exp(-v*6)*math.cos(v*15)+0.004*math.sin(2*math.pi*v/2.7)
        nx=GX+(LN[k][0]-LF[k][0])*S;ny=GY+(LN[k][1]-LF[k][1])*S*sy
        if al>=1: spear_back(fr,nx,ny,S)
        put(fr,sp,GX,GY,S,LF[k],sy=sy)
        if al>=1: spear_front(fr,nx,ny,S)
rng=np.random.RandomState(7);DUST=[(rng.uniform(-70,70),rng.uniform(.6,1.2),rng.uniform(12,26),rng.choice([-1,1])) for _ in range(7)]
def wide(t):
    fr=scene(t)
    if T0<=t<T_GL:
        n=int(round((t-T_GL)*FPS));k=(5+n)%NF;ph=2*math.pi*((n%NF)/NF);x,y=path(t);h=GY-y-150;y+=-7*math.sin(ph+0.4);nx=x+(FN[k][0]-FB[k][0])*S;ny=y+(FN[k][1]-FB[k][1])*S
        shadow(fr,x-170+h*0.2,GY+6,150,13,0.10);spear_back(fr,nx,ny,S);put(fr,FL[k],x,y,S,FB[k]);spear_front(fr,nx,ny,S)
    elif t>=T_GL:
        k=max(i for i in range(11) if t>=TS[i]);k=11 if (k==10 and 0.9<t-T_ST<1.5) else k;x,y=path(t) if k<6 else (GX,GY);h=max(0,(EY-y))*1.0 if k<6 else 0;shq=np.clip(1-h/500,0,1)
        shadow(fr,(x-150 if k<6 else GX-10)+h*0.2,GY+6,150*(1.25-0.3*shq),15*(1.2-0.3*shq),0.10+0.32*shq**2)
        draw_land(fr,k,t)
        if k<10 and TS[k+1]-t<=1.01/FPS: draw_land(fr,k+1,t,0.5)       # 次のコマを1コマだけ半分重ねてつなぐ
        d=t-T_TD
        if 0<d<1.1:
            for ox,sp_,r0,sd in DUST:
                q=eout(d/(0.9*sp_));al=(1-q)*0.6
                if al>0.03:
                    r=int(r0*(0.4+0.8*q));lay=np.zeros((2*r+4,2*r+4),np.float32);cv2.circle(lay,(r+2,r+2),r,1,-1,cv2.LINE_AA)
                    c=np.empty(lay.shape+(3,),np.uint8);c[:]=(150,185,215);blend(fr,c,lay*al,int(GX+ox+sd*90*q-r),int(GY-8-46*q*sp_+30*q*q-r))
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
CS=3.6
def big(k): return (cv2.bilateralFilter(cv2.resize(LD[k][0],None,fx=CS,fy=CS,interpolation=cv2.INTER_CUBIC),9,40,6),cv2.resize(LD[k][1],None,fx=CS,fy=CS,interpolation=cv2.INTER_CUBIC))
BIG={10:big(10),11:big(11)}
def close(t):
    fr=np.empty((1080,1920,3),np.uint8);fr[:]=SKY;fr[760:]=SKY2
    for sp,(x,y,sc,v) in zip(CLD,((-260,560,1.9,16),(1500,700,1.3,26),(60,90,1.0,34))):
        put(fr,sp,x-v*t+sp[0].shape[1]*sc/2,y+sp[0].shape[0]*sc,sc)
    k=11 if 2.6<t<3.5 else 10;B=BIG[k];br=1+0.006*math.sin(2*math.pi*t/2.7);fx,fy=900,1040
    nx=fx+(LN[k][0]-LF[k][0])*CS;ny=fy+(LN[k][1]-LF[k][1])*CS*br;ang=ANG+0.8*math.sin(2*math.pi*t/2.7)
    spear_back(fr,nx,ny,CS,ang);put(fr,B,fx,fy,1.0,(LF[k][0]*CS,LF[k][1]*CS),sy=br);spear_front(fr,nx,ny,CS,ang)
    c,s_=math.cos(math.radians(ang)),math.sin(math.radians(ang));dv=np.array([c,s_]);nv=np.array([-s_,c]);L=SPW*SPK*CS
    e0=np.array([nx,ny])-dv*L*0.42;e1=np.array([nx,ny])+dv*L*0.58;q=eout((t-0.8)/0.45)
    if q>0:
        for p in (e0-dv*12,e1+dv*12): cv2.line(fr,tuple((p-nv*40*q).astype(int)),tuple((p+nv*40*q).astype(int)),(60,50,40),7,cv2.LINE_AA)
        text(fr,int(e0[0]-330),int(e0[1]-30),'75センチ',ease((t-1.1)/0.4),(50,40,35),(255,255,255))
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
