"""lab/jissen-3：歩きの 2 版。作り手の指摘（2026-12-06）「地面に当たっている感じが無い」「体の節々の動きが無い」への直し。
① 足を地面に固定：地面についている間は、足の置き場所を世界に固定し、そこへ届く付け根の角度と脚の伸び縮みを逆算する（すべり 0・浮き 0）。足の裏は地面に平らに。足ごとの濃い影と、着いた時の小さな砂ぼこり。
② 節々の動き：首（頭の上下）・しっぽ・耳・まばたき・腹のゆれ・肩と腰の盛り上がり。
角度のもとは ChatGPT の JSON（ugoki.json）。JSON と変えた所は RESULTS.md に書く。"""
import json,subprocess,numpy as np,cv2,time,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from scipy.interpolate import griddata,CubicSpline
import rig
from rig import sm,LIMB,W as MW,H as MH
J=json.load(open('ugoki.json'))['walk'];N=int(round(J['cycle_seconds']*30));ph=np.array(J['phases']+[1.0])
per=lambda v:CubicSpline(ph,np.array(list(v)+[v[0]],float),bc_type='periodic')
FOOT={'leg_front_near':(985,815),'leg_hind_near':(205,815),'leg_front_far':(1210,812),'leg_hind_far':(430,812)}
KEY={'leg_front_near':('shoulder','elbow'),'leg_hind_near':('hip','knee'),'leg_front_far':('shoulder','elbow'),'leg_hind_far':('hip','knee')}
R=lambda v,t:np.stack([v[...,0]*np.cos(t)-v[...,1]*np.sin(t),v[...,0]*np.sin(t)+v[...,1]*np.cos(t)],-1)
def chain(L,F,src,a,kn,st,ank):
    """脚の曲げ：伸び縮み → 付け根 → ひじ・ひざ → 足首。src は (...,2)。a・kn・ank はラジアン（画面の回転の向き）"""
    P=np.array(L['P'],float);K=np.array(L['K'],float);Ak=np.array([F[0],F[1]-48.]);y=src[...,1]
    w1=sm(L['w1'][0],L['w1'][1],y);w2=sm(L['w2'][0],L['w2'][1],y);w3=sm(F[1]-78,F[1]-40,y)
    def upto(p,lv):
        yy_=p[...,1];a1=sm(L['w1'][0],L['w1'][1],yy_);d=p-P;d=np.stack([d[...,0],d[...,1]*(1+(st-1)*a1)],-1);q=P+R(d,a*a1)
        if lv==1:return q
        K1=upto(K,1);q=K1+R(q-K1,kn*sm(L['w2'][0],L['w2'][1],yy_))
        return q
    p2=upto(src,2);A2=upto(Ak,2);return A2+R(p2-A2,ank*w3)
def warp(L,F,a,kn,st,ank):
    x0,y0,x1,y1=L['box'];gx,gy=np.meshgrid(np.arange(x0,x1,7.),np.arange(y0,y1+14,7.));src=np.stack([gx,gy],-1);p=chain(L,F,src,a,kn,st,ank)
    X0,Y0,X1,Y1=max(0,x0-170),max(0,y0-40),min(MW,x1+170),MH
    ty,tx=np.mgrid[Y0:Y1,X0:X1].astype(np.float32);mp=griddata(p.reshape(-1,2),src.reshape(-1,2),(tx,ty),method='linear')
    mx=np.nan_to_num(mp[...,0],nan=-9).astype(np.float32);my=np.nan_to_num(mp[...,1],nan=-9).astype(np.float32)
    return (X0,Y0,X1,Y1),cv2.remap(L['rgb'],mx,my,cv2.INTER_LINEAR,borderValue=0),cv2.remap(L['al'],mx,my,cv2.INTER_LINEAR,borderValue=0)[...,None]
# ---- 歩きの組み立て
V=364.0;DROP=7.0                               # 1 周期に進む距離（完成図の画素。1 版で足の動きから出した値）／体を少し沈める
UP=per(J['body_up_down_percent_of_height']);TL=per(J['body_tilt']);NK=per(J['neck'])
ease=lambda t:t*t*(3-2*t)
def stance(n):
    on=J[n]['foot_on_ground'];i0=[i for i in range(8) if on[i] and not on[i-1]][0];return (i0*.125-.0625)%1,sum(on)*.125
def leg_state(n,u):
    L=LIMB[n];P=np.array(L['P'],float);F=np.array(FOOT[n],float);v=F-P-np.array([0,48.]);s0,sl=stance(n);r=((u-s0)%1)      # v＝付け根から足首まで（足首から下は、地面に平らなまま）
    bob=float(UP(u))/100*709;yg=F[1]-DROP+bob          # 体から見た地面の高さ
    def ik(tx):
        t=np.array([tx-P[0],yg-48-P[1]]);st=np.sqrt(max(1.,t@t-v[0]**2))/v[1];st=float(np.clip(st,.88,1.12));vs=np.array([v[0],v[1]*st])
        return float(np.arctan2(vs[0],vs[1])-np.arctan2(t[0],t[1])),st
    xc=F[0]+.5*(P[0]-F[0]);xa,xb=xc+V*sl/2,xc-V*sl/2                      # 着く場所・離れる場所（体から見て）
    if r<sl:
        a,st=ik(xa-V*r);lift=0;return dict(a=a,kn=0.0,st=st,ank=-a,on=1.0,lift=0.0,r=r/sl)
    s=(r-sl)/(1-sl);a0,st0=ik(xb);a1,st1=ik(xa);e=ease(s);a=a0+(a1-a0)*e;hump=np.sin(np.pi*s)
    kmax=np.radians(max(J[n][KEY[n][1]]));return dict(a=a,kn=kmax*hump,st=(st0+(st1-st0)*e)*(1-.13*hump),ank=-a*(1-hump)+np.radians(14)*hump*(1-s),on=0.0,lift=float(hump),r=s)
us=np.arange(N)/N;t0=time.time();POSE=[];ST=[]
for u in us:
    C=np.zeros((MH,MW,3),np.float32);A=np.zeros((MH,MW,1),np.float32);st={n:leg_state(n,u) for n in KEY}
    def put(box,rgb,al):
        X0,Y0,X1,Y1=box;C[Y0:Y1,X0:X1]=C[Y0:Y1,X0:X1]*(1-al)+rgb*al;A[Y0:Y1,X0:X1]=np.maximum(A[Y0:Y1,X0:X1],al)
    for n in ['leg_hind_far','leg_front_far']:s=st[n];put(*warp(LIMB[n],FOOT[n],s['a'],s['kn'],s['st'],s['ank']))
    put((0,0,MW,MH),rig.bodyRGB,rig.bodyAl[...,None])
    for n in ['leg_hind_near','leg_front_near']:s=st[n];put(*warp(LIMB[n],FOOT[n],s['a'],s['kn'],s['st'],s['ank']))
    POSE.append((C,A));ST.append(st)
print('54 コマの脚を作る時間',round(time.time()-t0),'秒')
# 足の位置の確かめ（体から見た足先 → 世界）
def foot_world(n,i):
    s=ST[i][n];L=LIMB[n];F=np.array(FOOT[n],float);p=chain(L,FOOT[n],F[None],s['a'],s['kn'],s['st'],s['ank'])[0];bob=float(UP(us[i]))/100*709
    return p[0]+V*us[i],p[1]+DROP-bob
for n in KEY:
    on=[i for i in range(N) if ST[i][n]['on']];s0=[i for i in on if (i-1)%N not in on][0];seq=[(s0+k)%N for k in range(len(on))]
    xs=np.unwrap(np.array([foot_world(n,i)[0] for i in seq])*2*np.pi/V)*V/(2*np.pi);ys=np.array([foot_world(n,i)[1] for i in seq])
    print(f' {n}：地面についている間の足のずれ 横 {xs.max()-xs.min():.1f}・縦 {ys.max()-ys.min():.1f} 画素（完成図の大きさ）／地面からの高さ {np.abs(ys-FOOT[n][1]).max():.1f}／いちばん上げた高さ {max(FOOT[n][1]-foot_world(n,i)[1] for i in range(N)):.0f}')
# ---- 節々の動き（組み上がったカバ全体を、少しずつ動かす）
yy,xx=np.mgrid[0:MH,0:MW].astype(np.float32)
def invrot(mx,my,c,ang):                      # ang＝場所ごとの回転（ラジアン・画面の向き）。逆向きに回した所から色を取る
    dx,dy=mx-c[0],my-c[1];ca,sa=np.cos(-ang),np.sin(-ang);return c[0]+dx*ca-dy*sa,c[1]+dx*sa+dy*ca
WH=sm(1170,1300,xx)*(1-sm(545,625,yy));WT=(1-sm(140,172,xx))*sm(290,400,yy)*(1-sm(560,600,yy))
box=lambda x0,x1,y0,y1,f=14:sm(x0-f,x0,xx)*(1-sm(x1,x1+f,xx))*sm(y0-f,y0,yy)*(1-sm(y1,y1+f,yy))
WEN=box(1322,1402,100,190);WEF=box(1385,1425,110,170)
gauss=lambda cx,cy,rx,ry:np.exp(-(((xx-cx)/rx)**2+((yy-cy)/ry)**2))
GB=gauss(620,600,330,120)*(1-sm(700,760,yy));GS=gauss(990,400,120,110);GH=gauss(300,400,130,120)
def second(C,A,i,f):
    u=us[i];t=f/30;C=C.copy();mx,my=xx.copy(),yy.copy()
    if any(abs(t-b)<.075 for b in (1.25,3.9,4.2)):            # まばたき（目を、まわりの肌の色でおおい、細い線）
        col=tuple(float(c) for c in C[262,1440]);cv2.ellipse(C,(1456,246),(13,12),0,0,360,col,-1,cv2.LINE_AA);cv2.ellipse(C,(1456,246),(10,5),0,20,160,(40,25,30),2,cv2.LINE_AA)
    hd=np.radians(float(NK(u-.06))*2.5)                       # 首：JSON の ±1.5 度を 2.5 倍・少し遅らせる
    mx,my=invrot(mx,my,(1215,330),-hd*WH)
    tl=np.radians(8*np.sin(2*np.pi*(u*1+.1))+3*np.sin(2*np.pi*t/3.6));mx,my=invrot(mx,my,(135,300),tl*WT)     # しっぽ
    fl=lambda t0:(np.sin((t-t0)/.22*np.pi*2)*np.exp(-(t-t0)*5) if 0<t-t0<.6 else 0)
    e=np.radians(18)*(fl(.7)+fl(2.9)+fl(4.6));mx,my=invrot(mx,my,(1352,196),e*WEN);mx,my=invrot(mx,my,(1402,168),e*.6*WEF)      # 耳
    my=my-3.2*np.sin(2*np.pi*(2*u)-2*np.pi*.12/1.8*2)*GB                                                   # 腹のゆれ（歩みの 2 倍の速さ・0.12 秒遅れ）
    sf=ST[i]['leg_front_near'];sh=ST[i]['leg_hind_near']
    my=my+5*(np.sin(np.pi*sf['r']) if sf['on'] else -.5*sf['lift'])*GS+5*(np.sin(np.pi*sh['r']) if sh['on'] else -.5*sh['lift'])*GH      # 体重が乗った側の肩・腰が盛り上がる
    mx=mx.astype(np.float32);my=my.astype(np.float32);return cv2.remap(C,mx,my,cv2.INTER_LINEAR,borderValue=0),cv2.remap(A,mx,my,cv2.INTER_LINEAR,borderValue=0)[...,None]
# ---- 書き出し
sc=.42;W,H=1280,720;GY=560;CY=3
ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','out/aruki_2版.mp4'],stdin=subprocess.PIPE)
rng=np.random.RandomState(3);peb=[(rng.randint(-200,1500),rng.randint(GY+6,GY+120),rng.randint(3,9)) for _ in range(60)];sheet=[];puffs=[]
for f in range(N*CY):
    i=f%N;u=us[i];C,A=second(*POSE[i],i,f);x=110+V*sc*f/N;bob=-float(UP(u))/100*709*sc;tl=float(TL(u))
    bg=np.zeros((H,W,3),np.float32);bg[:GY]=(189,226,243);bg[GY:]=(98,173,227);bg[GY-40:GY]=(130,190,232)
    for px,py,pr in peb:cv2.ellipse(bg,(px,py),(pr*2,pr),0,0,360,(80,150,205),-1)
    sh=np.zeros((H,W),np.float32);cx=x+(887-79)*sc;cv2.ellipse(sh,(int(cx),GY+5),(int(740*sc),int(34*sc)),0,0,360,.26,-1);sh=cv2.GaussianBlur(sh,(0,0),8)
    ct=np.zeros((H,W),np.float32)
    for n in KEY:                                             # 足ごとの濃い影：地面についている時だけ濃く、上がると薄く小さく
        fw=foot_world(n,i);fx=110+(fw[0]-V*u-79)*sc+V*sc*f/N;k=1-ST[i][n]['lift'];cv2.ellipse(ct,(int(fx),GY+3),(int((52+18*k)*sc*1.6),int(9*sc*1.6)),0,0,360,.18+.36*k,-1)
        if ST[i][n]['on'] and not ST[(i-1)%N][n]['on']:puffs.append([fx,f])
    sh=np.maximum(sh,cv2.GaussianBlur(ct,(0,0),2.2))[...,None];fr=bg*(1-sh)+np.float32([35,56,107])*sh
    Mt=cv2.getRotationMatrix2D((887,815),tl,sc);Mt[0,2]+=x+(887-79)*sc-887;Mt[1,2]+=GY+bob+DROP*sc-815
    c=cv2.warpAffine(C,Mt,(W,H),flags=cv2.INTER_AREA);a=cv2.warpAffine(A,Mt,(W,H),flags=cv2.INTER_AREA)[...,None];fr=fr*(1-a)+c*a
    for px,f0 in puffs:                                       # 着いた時の砂ぼこり（小さく・すぐ消える）
        k=(f-f0)/9
        if 0<=k<1:
            ov=np.zeros((H,W),np.float32)
            for d in (-1,1):cv2.ellipse(ov,(int(px+d*(10+26*k)),int(GY-2-10*k)),(int(8+12*k),int(5+7*k)),0,0,360,.5*(1-k),-1)
            ov=cv2.GaussianBlur(ov,(0,0),3)[...,None];fr=fr*(1-ov)+np.float32([170,214,240])*ov
    fr8=np.clip(fr,0,255).astype(np.uint8);ff.stdin.write(fr8.tobytes())
    if f in (0,7,14,20,27,34,41,47):sheet.append(cv2.resize(fr8[230:640,max(0,int(x)-20):int(x)+820],(520,254)))
ff.stdin.close();ff.wait();cv2.imwrite('out/aruki_2版_8コマ.png',np.vstack([np.hstack(sheet[:4]),np.hstack(sheet[4:])]))
