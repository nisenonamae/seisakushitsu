"""lab/jissen-3：歩きの 4 版＝「切らない」作り（2026-12-06）。
手前の脚を、胴から切り離さない。胴＋頭＋手前の脚 2 本を「1 枚の皮」として持ち、骨に近い所ほど大きく動くように、その 1 枚を曲げる。
切れ目が無いので、切れ・突起・のぞきが、仕組みの上で起きない。奥の脚 2 本だけが別の層（皮の後ろ）。
コマごとに自動の点検（かたまりの数・突起・ひび・折り重なり・半透明の筋）を行い、数字で出す。
（以下は 3 版の説明）歩きの 3 版（2 版をもとに、作り手の 3 つの指摘を直した。下の「3 版で変えた所」）。
（以下は 2 版の説明）歩きの 2 版。作り手の指摘（2026-12-06）「地面に当たっている感じが無い」「体の節々の動きが無い」への直し。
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
# ---- 1 枚の皮（4 版）
EL0=lambda k:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k))
_near_raw={'leg_front_near':rig.NF,'leg_hind_near':rig.NH}
_farfree=cv2.morphologyEx((rig.fg&(rig.yy>rig.ybf[None,:]+1)&~rig.NF&~rig.NH).astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5),np.uint8)).astype(bool)   # 奥の脚の、見えている所
_nd=cv2.dilate((rig.NF|rig.NH).astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool)
_sm=rig.fg&~_farfree&((rig.yy<=rig.ybf[None,:]+2)|_nd)                 # 腹の線より下は、手前の脚だけ（奥の脚との間の、細い切れはしを皮に入れない）
_low=rig.yy>rig.ybf[None,:]+2;_op=cv2.morphologyEx(_sm.astype(np.uint8),cv2.MORPH_OPEN,EL0(9)).astype(bool);_sm=np.where(_low,_op,_sm)
_n,_lab,_st,_=cv2.connectedComponentsWithStats(_sm.astype(np.uint8));_sm=_lab==(1+int(np.argmax(_st[1:,4])))   # いちばん大きい 1 かたまりだけ
SHEET_RGB=rig.MF.copy();SHEET_AL=cv2.GaussianBlur(_sm.astype(np.float32),(0,0),.8)
RW=110.0                                            # 重みが 1 → 0 に落ちる幅（脚の形からの距離）
_lowf=sm(rig.ybf[None,:]+10,rig.ybf[None,:]+70,rig.yy.astype(np.float32))        # 腹の線より下（＝脚しか無い所）では、脚のまわりを丸ごと脚と一緒に動かす。足首の回りで網が折れない
def _wf(m):
    d=cv2.distanceTransform((~m).astype(np.uint8),cv2.DIST_L2,5);return ((1-sm(0,RW,d))*(1-_lowf)+(1-sm(RW-14,RW,d))*_lowf).astype(np.float32)
WF={n:_wf(m) for n,m in _near_raw.items()}
def chain_w(L,F,src,w,a,kn,st,ank):
    """重みの画（w）で曲げる版。w＝その点の重み（0＝動かない〜1＝脚と一緒）"""
    P=np.array(L['P'],float);K=np.array(L['K'],float);Ak=np.array([F[0],F[1]-48.]);y=src[...,1]
    def rigidpt(p,lv):                                # 脚の中の点（重み 1）が、どこへ行くか
        d=p-P;d=np.array([d[0],d[1]*st]);q=P+R(d,a)
        if lv==1:return q
        K1=rigidpt(K,1);return K1+R(q-K1,kn*float(sm(L['w2'][0],L['w2'][1],p[1])))
    d=src-P;d=np.stack([d[...,0],d[...,1]*(1+(st-1)*w)],-1);q=P+R(d,a*w)
    K1=rigidpt(K,1);q=K1+R(q-K1,kn*sm(L['w2'][0],L['w2'][1],y)*w)
    A2=rigidpt(Ak,2);return A2+R(q-A2,ank*sm(F[1]-78,F[1]-40,y)*w)
FOLD=[]
def sheet_warp(rgb,al,n,stt):
    L=LIMB[n];F=FOOT[n];m=_near_raw[n];ys,xs=np.where(m);x0,y0,x1,y1=max(0,xs.min()-240),max(0,ys.min()-200),min(MW,xs.max()+240),MH
    gx,gy=np.meshgrid(np.arange(x0,x1+7,7.),np.arange(y0,y1+7,7.));src=np.stack([gx,gy],-1)
    w=cv2.remap(WF[n],gx.astype(np.float32),gy.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    p=chain_w(L,F,src,w,stt['a'],stt['kn'],stt['st'],stt['ank'])
    e1=p[:-1,1:]-p[:-1,:-1];e2=p[1:,:-1]-p[:-1,:-1];jac=e1[...,0]*e2[...,1]-e1[...,1]*e2[...,0]          # 折り重なり（網の目が裏返った所）
    aa=cv2.remap(al,gx.astype(np.float32),gy.astype(np.float32),cv2.INTER_LINEAR)[:-1,:-1];FOLD.append(int(((jac<=0)&(aa>.5)).sum()))
    ty,tx=np.mgrid[y0:y1,x0:x1].astype(np.float32);P2=p.reshape(-1,2);S2=src.reshape(-1,2);W2=w.reshape(-1)
    # 皮は 1 枚のまま、「脚の側」と「胴の側」を 2 回に分けて写す。脚が腹の前を通るときは、折れずに「上に重なる」
    def one(sel,leg):
        mp=griddata(P2[sel],S2[sel],(tx,ty),method='linear');nan=np.isnan(mp[...,0])
        mx=np.where(nan,tx,mp[...,0]).astype(np.float32);my=np.where(nan,ty,mp[...,1]).astype(np.float32)
        ws=cv2.remap(WF[n],mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        ok=(sm(.40,.60,ws)*(~nan)) if leg else ((ws<.62)|nan)          # 脚の側は、境目をぼかして重ねる（境目のぎざぎざを出さない）
        return cv2.remap(rgb,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE),cv2.remap(al,mx,my,cv2.INTER_LINEAR,borderValue=0)*ok
    bad=np.zeros(w.shape,np.uint8);bad[:-1,:-1]=(jac<.3*49);bad=cv2.dilate(bad,np.ones((3,3),np.uint8)).reshape(-1)>0     # つぶれた・裏返った網の目の点は使わず、まわりの確かな点からなめらかにつなぐ
    ra,aa_=one(((W2<=.62)&~bad)|(W2<.04),False);rb,ab=one(((W2>=.38)&~bad)|(W2>.96),True);ab3=ab[...,None]
    r0=rgb[y0:y1,x0:x1];a0=al[y0:y1,x0:x1];wr=WF[n][y0:y1,x0:x1];hole=(aa_<.5)&(ab<.5)&(a0>.5)&(wr<.5)&(cv2.erode((a0>.5).astype(np.uint8),EL0(15))>0)   # どちらにも入らなかった胴の中の穴は、動かす前の胴で埋める
    ra=np.where(hole[...,None],r0,ra);aa_=np.where(hole,a0,aa_)
    rgb=rgb.copy();al=al.copy();rgb[y0:y1,x0:x1]=ra*(1-ab3)+rb*ab3;al[y0:y1,x0:x1]=np.maximum(aa_,ab);return rgb,al
# ---- 自動の点検：1 コマの影絵（A）から、不具合の量を数える。立ち姿の値との差を見る
EL=lambda k:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k))
def tenken(A):
    S=(A[...,0]>.5).astype(np.uint8);n,lab,stt,_=cv2.connectedComponentsWithStats(S);kata=int(sum(1 for i in range(1,n) if stt[i,4]>30))
    toge=int((S&(1-cv2.morphologyEx(S,cv2.MORPH_OPEN,EL(15))))[380:740].sum())          # 突起：細く飛び出た所（付け根の高さだけ。しっぽ・耳・足の指は見ない）
    hibi=int((cv2.morphologyEx(S,cv2.MORPH_CLOSE,EL(7))&(1-S))[380:740].sum())          # ひび・欠け：細い切れこみ
    inner=cv2.erode(S,EL(9));suji=int(((A[...,0]<.9)&(inner>0)).sum())                   # 半透明の筋：体の中なのに、すけている所
    return dict(かたまり=kata,突起=toge,ひび=hibi,すけ=suji)
# ---- 歩きの組み立て
# 3 版で変えた所：
#  ① 足の運び：カバは、ゆっくり歩く時も「斜めの 2 本がほぼ同時」（トロット型）。地面についた時刻（周期を 1 として。左後ろを 0）：右後ろ 0.51・右前 0.94・左前 0.46（上の論文の平均）。
#     地面についている割合は 0.75（論文のゆっくり歩きは 0.75〜0.94。ほかの報告 0.73〜0.79）。1 周期 1.8 秒（ほかの報告の 0.50〜0.65 回/秒の中）。
#  ② 体の傾きも入れて足の置き場所を逆算する（2 版は傾きを入れておらず、後ろ足が浮いた）。
#  ③ 後ろ脚のまん中の関節は、前脚と逆向きに曲げる（後ろ脚の関節＝かかとは、後ろへ「く」の字に出る）。
V=364.0;DROP=7.0;DF=.75
TD={'leg_hind_near':0.0,'leg_front_far':0.94,'leg_hind_far':0.51,'leg_front_near':0.46}     # 手前＝論文の「左」と置いた（左右は対称なので、どちらでも同じ）
UP=lambda u:.55*np.cos(2*np.pi*2*(u-.375))        # 体の上下（体高の %）：2 本で支えるまん中でいちばん高い（ゆっくり歩きの「乗りこえる」動き。これは Claude の仮定）
TL=lambda u:.45*np.sin(2*np.pi*2*(u-.25))         # 体の傾き（度）
NK=lambda u:-1.5*np.cos(2*np.pi*2*(u-.375))       # 首：体が上がると頭は少し下がる
ease=lambda t:t*t*(3-2*t)
CLIP=[]
def to_local(p,u):                                 # 傾く前の体の座標 → 絵（完成図）の座標
    Mt=cv2.getRotationMatrix2D((887,815),float(TL(u)),1.0);Mi=cv2.invertAffineTransform(Mt);return Mi[:,:2]@np.array(p,float)+Mi[:,2]
def leg_state(n,u):
    L=LIMB[n];P=np.array(L['P'],float);F=np.array(FOOT[n],float);v=F-P-np.array([0,48.]);s0,sl=TD[n],DF;r=((u-s0)%1)
    hind='hind' in n
    def ik(tx,uu):
        yg=F[1]-DROP+float(UP(uu))/100*709;st=1.0
        for _ in range(4):                                                                  # 足首から下も一緒に伸び縮みするので、その分を入れて解き直す（入れないと 5 画素ほど浮き沈みした）
            A=to_local((tx,yg-48*st),uu);t=A-P;st=np.sqrt(max(1.,t@t-v[0]**2))/v[1]
        st0_=st;st=float(np.clip(st,.86,1.14));CLIP.append(abs(st0_-st)>1e-6);vs=np.array([v[0],v[1]*st])
        return float(np.arctan2(vs[0],vs[1])-np.arctan2(t[0],t[1])),st
    xc=F[0]+.5*(P[0]-F[0]);xa,xb=xc+V*sl/2,xc-V*sl/2;tlr=np.radians(float(TL(u)))
    if r<sl:
        a,st=ik(xa-V*r,u);return dict(a=a,kn=0.0,st=st,ank=-a+tlr,on=1.0,lift=0.0,r=r/sl)
    s=(r-sl)/(1-sl);a0,st0=ik(xb,(s0+sl)%1);a1,st1=ik(xa,s0);e=ease(s);a=a0+(a1-a0)*e;hump=np.sin(np.pi*s)
    kmax=np.radians(max(J[n][KEY[n][1]]))*(-.7 if hind else 1.0)
    return dict(a=a,kn=kmax*hump,st=(st0+(st1-st0)*e)*(1-.13*hump),ank=(-a+tlr)*(1-hump)+np.radians(14)*hump*(1-s),on=0.0,lift=float(hump),r=s)
us=np.arange(N)/N;t0=time.time();POSE=[];ST=[]
for u in us:
    C=np.zeros((MH,MW,3),np.float32);A=np.zeros((MH,MW,1),np.float32);st={n:leg_state(n,u) for n in KEY}
    def put(box,rgb,al):
        X0,Y0,X1,Y1=box;C[Y0:Y1,X0:X1]=C[Y0:Y1,X0:X1]*(1-al)+rgb*al;A[Y0:Y1,X0:X1]=np.maximum(A[Y0:Y1,X0:X1],al)
    for n in ['leg_hind_far','leg_front_far']:s=st[n];put(*warp(LIMB[n],FOOT[n],s['a'],s['kn'],s['st'],s['ank']))
    srgb,sal=SHEET_RGB,SHEET_AL
    for n in ['leg_hind_near','leg_front_near']:srgb,sal=sheet_warp(srgb,sal,n,st[n])
    put((0,0,MW,MH),srgb,sal[...,None])
    POSE.append((C,A));ST.append(st)
def rest_pose():
    C=np.zeros((MH,MW,3),np.float32);A=np.zeros((MH,MW,1),np.float32)
    for n in ['leg_hind_far','leg_front_far']:
        b,rgb,al=warp(LIMB[n],FOOT[n],0,0,1,0);X0,Y0,X1,Y1=b;C[Y0:Y1,X0:X1]=C[Y0:Y1,X0:X1]*(1-al)+rgb*al;A[Y0:Y1,X0:X1]=np.maximum(A[Y0:Y1,X0:X1],al)
    al=SHEET_AL[...,None];C=C*(1-al)+SHEET_RGB*al;A=np.maximum(A,al);return C,A
T0=tenken(rest_pose()[1]);TT=[tenken(A) for C,A in POSE]
print('自動の点検（立ち姿 → 歩きの 54 コマの最大。突起・ひび・すけは画素数）：'+'／'.join(f"{k} {T0[k]}→{max(t[k] for t in TT)}（コマ {int(np.argmax([t[k] for t in TT]))}）" for k in T0),'／折り重なり',max(FOLD) if FOLD else 0)
_d=np.abs((rest_pose()[0]*rest_pose()[1]+np.float32([176,217,234])*(1-rest_pose()[1]))-np.where(rig.fg[...,None],rig.M,np.float32([176,217,234]))).mean(-1);print('立ち姿と完成図の差：5 より大きく違う画素',round(float((_d>5).mean()*100),2),'%')
print('伸び縮みの限界に当たった回数',sum(CLIP),'/',len(CLIP));print('54 コマの脚を作る時間',round(time.time()-t0),'秒')
# 足の位置の確かめ（体から見た足先 → 世界）
def foot_world(n,i):
    s=ST[i][n];L=LIMB[n];F=np.array(FOOT[n],float);p=(chain_w(L,FOOT[n],F[None],np.ones(1),s['a'],s['kn'],s['st'],s['ank'])[0] if 'near' in n else chain(L,FOOT[n],F[None],s['a'],s['kn'],s['st'],s['ank'])[0]);bob=float(UP(us[i]))/100*709;Mt=cv2.getRotationMatrix2D((887,815),float(TL(us[i])),1.0);q=Mt[:,:2]@p+Mt[:,2]
    return q[0]+V*us[i],q[1]+DROP-bob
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
    my=my-3.2*np.cos(2*np.pi*2*(u-.375-.12/1.8))*GB                                                   # 腹のゆれ（歩みの 2 倍の速さ・0.12 秒遅れ）
    sf=ST[i]['leg_front_near'];sh=ST[i]['leg_hind_near']
    my=my+5*(np.sin(np.pi*sf['r']) if sf['on'] else -.5*sf['lift'])*GS+5*(np.sin(np.pi*sh['r']) if sh['on'] else -.5*sh['lift'])*GH      # 体重が乗った側の肩・腰が盛り上がる
    mx=mx.astype(np.float32);my=my.astype(np.float32);return cv2.remap(C,mx,my,cv2.INTER_LINEAR,borderValue=0),cv2.remap(A,mx,my,cv2.INTER_LINEAR,borderValue=0)[...,None]
# ---- 書き出し
sc=.42;W,H=1280,720;GY=560;CY=3
ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','out/aruki_4版.mp4'],stdin=subprocess.PIPE)
rng=np.random.RandomState(3);peb=[(rng.randint(-200,1500),rng.randint(GY+28,GY+140),rng.randint(2,5)) for _ in range(70)];sheet=[];puffs=[]
for f in range(N*CY):
    i=f%N;u=us[i];C,A=second(*POSE[i],i,f);x=110+V*sc*f/N;bob=-float(UP(u))/100*709*sc;tl=float(TL(u))
    bg=np.zeros((H,W,3),np.float32);bg[:GY]=(189,226,243);bg[GY:]=(98,173,227);bg[GY-40:GY]=(130,190,232)
    for px,py,pr in peb:cv2.ellipse(bg,(px,py),(pr*2,pr),0,0,360,(88,160,214),-1)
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
ff.stdin.close();ff.wait();cv2.imwrite('out/aruki_4版_8コマ.png',np.vstack([np.hstack(sheet[:4]),np.hstack(sheet[4:])]))
# 点検でいちばん悪かったコマを、影絵つきで書き出す（赤＝突起・青＝ひび）
def mark(i):
    C,A=POSE[i];S=(A[...,0]>.5).astype(np.uint8);im=(C*A+np.float32([176,217,234])*(1-A)).copy()
    tg=(S&(1-cv2.morphologyEx(S,cv2.MORPH_OPEN,EL(15))))>0;hb=(cv2.morphologyEx(S,cv2.MORPH_CLOSE,EL(7))&(1-S))>0;tg[:380]=0;tg[740:]=0;hb[:380]=0;hb[740:]=0
    im[cv2.dilate(tg.astype(np.uint8),EL(5))>0]=(0,0,255);im[cv2.dilate(hb.astype(np.uint8),EL(5))>0]=(255,80,0);im=np.ascontiguousarray(np.clip(im,0,255).astype(np.uint8));cv2.putText(im,f'{i}',(20,400),0,2,(0,0,0),4);return cv2.resize(im[330:887],None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA)
worst=sorted(range(N),key=lambda i:-(TT[i]['ひび']+TT[i]['突起']*3))[:1]+[int(np.argmax([t['突起'] for t in TT])),int(np.argmax([t['かたまり'] for t in TT]))]
cv2.imwrite('out/tenken_わるいコマ.png',np.vstack([mark(i) for i in dict.fromkeys(worst)]))
def crop(i,x0,x1):
    C,A=POSE[i];im=np.clip(C*A+np.float32([176,217,234])*(1-A),0,255).astype(np.uint8);return im[380:887,x0:x1]
cv2.imwrite('/tmp/z4.png',np.vstack([np.hstack([crop(i,60,620) for i in (0,5,12,20)]),np.hstack([crop(i,60,620) for i in (27,33,40,48)]),np.hstack([crop(i,760,1320) for i in (0,5,12,20)]),np.hstack([crop(i,760,1320) for i in (27,33,40,48)])])[::2,::2])
