import sys,math,subprocess,numpy as np,cv2
src=open('/tmp/w/clip4/mk.py').read();exec(src[:src.index("FPS=30;GX,GY")])
import rig
from rig import bird,mix,FLY,GLIDE,FLARE,TOUCH,STAND,pose_points
FPS=30;GX,GY=1290,905;RS=0.78
T0=0.6;T_GL=T0+1.35;T_A=T_GL+0.40;T_FL=T_A+0.55;T_TD=T_FL+0.38;T_HF=T_TD+0.30;T_ST=T_HF+0.55;T1=T_ST+2.3;T2=T1+4.6
def stand_xy(p,sc):
    hip,foot=pose_points(p,sc);return GX-foot[0],GY-foot[1]
TDX,TDY=stand_xy(TOUCH,RS);FX,FY=TDX-90,TDY-230      # ブレーキをかけ終わる位置
def pose(t):
    """時間 → 姿勢・胴の位置（全部なめらかにつながる）"""
    if t<T_FL:
        u=(t-T0)/(T_FL-T0);x=-420+(FX+420)*(1-(1-u)**1.45);y=150+40*math.sin(u*2.6)+(FY-150)*(u**2.3)
    if t<T_GL:
        ph=2*math.pi*2.25*(t-T0);v=math.sin(ph);w=v if v>0 else 0.82*v;p=dict(FLY,wing=w,wingF=math.sin(ph-0.35) if math.sin(ph-0.35)>0 else 0.82*math.sin(ph-0.35),body=4+2.5*math.sin(ph-1.2),leg=82+3*math.sin(ph),leg2=86+3*math.sin(ph-0.5),head=-4+1.5*math.sin(ph-1.6))
        # 羽ばたきから滑空へ、最後の0.25秒でなめらかに移る
        k=ease((t-(T_GL-0.25))/0.25);p=mix(dict(p,wingF=p['wingF']),dict(GLIDE,wingF=GLIDE['wing']),k) if k>0 else p
        return p,x,y-9*math.cos(ph)*(1-k)
    if t<T_A:
        g=(t-T_GL)/(T_A-T_GL);p=dict(GLIDE);p['wing']=0.28+0.05*math.sin(g*6);p['body']=6+4*g;return p,x,y
    if t<T_FL:
        g=ease((t-T_A)/(T_FL-T_A));p=mix(dict(GLIDE,body=10),FLARE,g);p['wing']+= -0.35*math.sin(g*math.pi*2)*g   # ブレーキの羽ばたき
        return p,x,y
    if t<T_TD:
        g=(t-T_FL)/(T_TD-T_FL);e=g*g;p=mix(FLARE,TOUCH,ease(g));p['wing']=1.0-0.45*math.sin(g*math.pi);return p,FX+(TDX-FX)*ease(g),FY+(TDY-FY)*e
    if t<T_HF:
        g=(t-T_TD)/(T_HF-T_TD);p=dict(TOUCH);d=math.sin(g*math.pi);p['body']=40-6*d;p['neck']=70-5*d;p['legs']=0.82*(1-0.10*d);p['wing']=0.9-0.25*d
        x,y=stand_xy(p,RS);return p,x,y
    if t<T_ST:
        g=ease((t-T_HF)/(T_ST-T_HF));p=mix(dict(TOUCH,frot=0),dict(STAND,frot=0),g);p['wing']=0.9*(1-g)+0.3*g;p['fold']=ease((g-0.45)/0.55);x,y=stand_xy(p,RS);return p,x,y
    v=t-T_ST;p=dict(STAND);p['body']=30+1.0*math.exp(-v*4)*math.cos(v*11)+0.5*math.sin(2*math.pi*v/3.1)
    p['neck']=78+2.2*math.sin(2*math.pi*v/2.9)+3*math.exp(-v*3)*math.cos(v*9);p['head']=-3+4*ease((v-0.7)/0.35)*(1-ease((v-1.5)/0.4))
    x,y=stand_xy(p,RS);return p,x,y
rng=np.random.RandomState(7);DUST=[(rng.uniform(-70,70),rng.uniform(.6,1.2),rng.uniform(12,26),rng.choice([-1,1])) for _ in range(7)]
def wide(t):
    fr=scene(t)
    if t>=T0:
        p,x,y=pose(t);grow=0.86+0.14*ease((t-T0)/(T_FL-T0));h=max(0,(TDY-y));sh=np.clip(1-h/650,0,1)
        shadow(fr,(x-40 if t<T_FL else GX-20)+h*0.20,GY+6,(150 if p.get('fold',0)<0.5 else 120)*(1.25-0.3*sh),15*(1.2-0.3*sh),0.10+0.32*sh**2)
        bird(fr,x,y,RS*grow,p,blink=(0.9<t-T_ST<1.0))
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
    if 0<d<0.3: cy+=6*math.exp(-d*14)*math.cos(d*60)
    k=ease((t-(T1-0.6))/0.6)
    if k>0: z=z+2.0*k*k;cx=cx+(GX+40-cx)*k;cy=cy+(GY-330-cy)*k
    vw,vh=1920/z,1080/z;cx=min(max(cx,vw/2),1920-vw/2);cy=min(max(cy,vh/2),1080-vh/2)
    M=np.float32([[z,0,960-cx*z],[0,z,540-cy*z]]);fr=cv2.warpAffine(fr,M,(1920,1080),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    text(fr,90,60,'1822年 春',ease((t-0.2)/0.5)*(1-ease((t-T_ST-0.4)/0.6)))
    return fr
def close(t):
    fr=np.empty((1080,1920,3),np.uint8);fr[:]=SKY;fr[760:]=SKY2
    for sp,(x,y,sc,v) in zip(CLD,((-260,560,1.9,16),(1500,700,1.3,26),(60,90,1.0,34))):
        put(fr,sp,x-v*t+sp[0].shape[1]*sc/2,y+sp[0].shape[0]*sc,sc)
    p=dict(STAND);p['neck']=78+2.5*math.sin(2*math.pi*t/2.9);p['body']=30+0.6*math.sin(2*math.pi*t/3.1)
    p['head']=-3+7*ease((t-2.3)/0.4)*(1-ease((t-3.4)/0.5))
    info=bird(fr,900,760,1.75,p,blink=(1.9<t<2.02 or 3.7<t<3.8))
    e0,e1=info['s0'],info['s1'];dv=(e1-e0)/np.linalg.norm(e1-e0);nv=np.array([-dv[1],dv[0]]);k=eout((t-0.8)/0.45)
    if k>0:
        for q in (e0-dv*8,e1+dv*8): cv2.line(fr,tuple((q-nv*40*k).astype(int)),tuple((q+nv*40*k).astype(int)),(60,50,40),7,cv2.LINE_AA)
        text(fr,int(e0[0]-60),int(e0[1]-150),'75センチ',ease((t-1.1)/0.4),(50,40,35),(255,255,255))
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
