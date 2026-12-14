import sys,math,subprocess,numpy as np,cv2
src=open('/tmp/w/clip4/mk.py').read()
exec(src[:src.index("FL=comps(")]);exec(src[src.index("# ---- 背景の部品"):src.index("FPS=30;GX,GY")])
FL=comps(*keyG(load('flap12.png')),minA=6000,rows=3);LD=comps(*keyG(load('land12.png')),minA=6000,rows=3);print(len(FL),len(LD))
def beak(sp):
    o,a=sp;b,g,r=[o[...,i].astype(int) for i in range(3)];m=(r>150)&(g<125)&(b<115)&(r>g+60)&(a>0.6);m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    xs=np.where(m.max(axis=0)>0)[0];x=xs.max();return int(x),int(np.mean(np.where(m[:,x-3:x+1].max(axis=1)>0)[0]))
def feet(sp):
    a=sp[1];ys=np.where(a.max(axis=1)>0.5)[0];yb=ys.max();xs=np.where(a[yb-6:yb+1].max(axis=0)>0.5)[0];return int(xs.mean()),int(yb)
FB=[beak(s) for s in FL];LB=[beak(s) for s in LD];LF=[feet(s) for s in LD]
FPS=30;GX,GY=1290,905;S=1.32
T0=0.6;T_GL=T0+1.5
DUR=[0.27,0.13,0.13,0.17,0.13,0.13, 0.17,0.20,0.17,0.17,0.27]      # 着地の各コマの長さ（最後のコマは立ち続ける）
TS=[T_GL];[TS.append(TS[-1]+d) for d in DUR];T_TD=TS[6];T_ST=TS[11];T1=T_ST+2.2;T2=T1+4.6
EX=GX+(LB[5][0]-LF[5][0])*S;EY=GY-14+(LB[5][1]-LF[5][1])*S                    # 着く寸前のくちばしの位置
def path(t):
    u=min((t-T0)/(TS[5]+DUR[5]-T0),1);return -380+(EX+380)*(1-(1-u)**1.5), 150+45*math.sin(u*2.5)+(EY-150)*(u**2.3)
def draw_land(fr,k,t,al=1.0):
    sp=LD[k] if al>=1 else (LD[k][0],LD[k][1]*al)
    if k<6: x,y=path(t);put(fr,sp,x,y,S,LB[k])
    else:
        sy=1.0
        if k==6: sy=1-0.05*math.sin(math.pi*min((t-TS[6])/DUR[6],1))
        if k==11: v=t-T_ST;sy=1-0.02*math.exp(-v*6)*math.cos(v*15)+0.004*math.sin(2*math.pi*v/2.7)
        put(fr,sp,GX,GY,S,LF[k],sy=sy)
rng=np.random.RandomState(7);DUST=[(rng.uniform(-70,70),rng.uniform(.6,1.2),rng.uniform(12,26),rng.choice([-1,1])) for _ in range(7)]
def wide(t):
    fr=scene(t)
    if T0<=t<T_GL:
        n=int(round((t-T_GL)*FPS));k=(4+n)%12;ph=2*math.pi*((n%12)/12);x,y=path(t);h=GY-y-150
        shadow(fr,x-170+h*0.2,GY+6,150,13,0.10);put(fr,FL[k],x,y-7*math.sin(ph+0.4),S,FB[k],rot=-1.5*math.sin(ph))
    elif t>=T_GL:
        k=max(i for i in range(12) if t>=TS[i]);x,y=path(t) if k<6 else (GX,GY);h=max(0,(EY-y))*1.0 if k<6 else 0;shq=np.clip(1-h/500,0,1)
        shadow(fr,(x-150 if k<6 else GX-10)+h*0.2,GY+6,150*(1.25-0.3*shq),15*(1.2-0.3*shq),0.10+0.32*shq**2)
        draw_land(fr,k,t)
        if k<11 and TS[k+1]-t<=1.01/FPS: draw_land(fr,k+1,t,0.5)       # 次のコマを1コマだけ半分重ねてつなぐ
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
CS=3.6;so,sa=LD[11];BIG=(cv2.bilateralFilter(cv2.resize(so,None,fx=CS,fy=CS,interpolation=cv2.INTER_CUBIC),9,40,6),cv2.resize(sa,None,fx=CS,fy=CS,interpolation=cv2.INTER_CUBIC))
hh,ww=sa.shape;m=sa>0.6;L=m[:, :int(ww*0.45)];ys=np.where(L.max(axis=1))[0];y0=ys.min();E0=np.array([np.where(L[y0])[0].mean(),y0],float)
R=m.copy();R[:int(hh*0.4)]=False;xs=np.where(R.max(axis=0))[0];x1=xs.max();E1=np.array([x1,np.where(R[:,x1])[0].mean()],float)
def close(t):
    fr=np.empty((1080,1920,3),np.uint8);fr[:]=SKY;fr[760:]=SKY2
    for sp,(x,y,sc,v) in zip(CLD,((-260,560,1.9,16),(1500,700,1.3,26),(60,90,1.0,34))):
        put(fr,sp,x-v*t+sp[0].shape[1]*sc/2,y+sp[0].shape[0]*sc,sc)
    bh,bw=BIG[1].shape;ox,oy=960-bw//2-40,1040-bh;br=1+0.006*math.sin(2*math.pi*t/2.7);h=int(bh*br)
    blend(fr,cv2.resize(BIG[0],(bw,h)),cv2.resize(BIG[1],(bw,h)),ox,oy-(h-bh))
    e0=np.array([ox,oy])+E0*CS;e1=np.array([ox,oy])+E1*CS;dv=(e1-e0)/np.linalg.norm(e1-e0);nv=np.array([-dv[1],dv[0]]);q=eout((t-0.8)/0.45)
    if q>0:
        for p in (e0-dv*10,e1+dv*10): cv2.line(fr,tuple((p-nv*40*q).astype(int)),tuple((p+nv*40*q).astype(int)),(60,50,40),7,cv2.LINE_AA)
        text(fr,int(e0[0]-300),int(e0[1]+40),'75センチ',ease((t-1.1)/0.4),(50,40,35),(255,255,255))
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
