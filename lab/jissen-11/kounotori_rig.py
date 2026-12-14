import numpy as np,cv2,math
def keyG(im):
    b,g,r=[im[...,i].astype(np.float32) for i in range(3)]
    gn=g-np.maximum(r,b);a=np.clip(1-(gn-25)/60,0,1);a=cv2.erode(a,np.ones((3,3),np.uint8));a=cv2.GaussianBlur(a,(0,0),0.7);a[a<0.05]=0
    o=im.copy();o[...,1]=np.where(a<0.98,np.minimum(g,np.maximum(r,b)+10),g).astype(np.uint8);return o,a
im=cv2.imread('/tmp/w/ai/parts.png')[...,:3];O,Aall=keyG(im)
def part(x0,y0,x1,y1):
    m=np.zeros(Aall.shape,np.float32);m[y0:y1,x0:x1]=1;a=Aall*m;ys,xs=np.where(a>0.2);X0,X1,Y0,Y1=xs.min()-3,xs.max()+4,ys.min()-3,ys.max()+4
    return O[Y0:Y1,X0:X1].copy(),a[Y0:Y1,X0:X1].copy()
P=dict(torso=part(50,80,505,300),neck=part(540,120,800,200),head=part(840,90,1120,235),wingN=part(640,215,980,550),wingF=part(990,195,1330,550),fold=part(55,410,530,625),leg=part(570,370,680,705),spear=part(730,600,1290,680))
for k in ('wingN','wingF'):
    o,a=P[k];b,g,r=[o[...,i].astype(int) for i in range(3)];a=a.copy();rm=cv2.dilate(((r>g+40)&(r>b+40)).astype(np.uint8),np.ones((9,9),np.uint8))>0;a[rm]=0;P[k]=(o,a)
P['wingF']=(P['wingF'][0][:,::-1].copy(),P['wingF'][1][:,::-1].copy())
# 尾を少し暗い面にしてある部分はそのまま。脚（奥）は少し暗くする
lo,la=P['leg'];P['legF']=((lo*0.78).astype(np.uint8),la)
def fr(p,fx,fy): h,w=P[p][1].shape;return np.array([fx*w,fy*h],float)
PIV=dict(shoulder=fr('torso',0.68,0.34),neckbase=fr('torso',0.90,0.33),hip=fr('torso',0.56,0.86),tcen=fr('torso',0.55,0.55),
 nbase=fr('neck',0.05,0.50),ntip=fr('neck',0.93,0.42),hcen=fr('head',0.17,0.43),wroot=fr('wingN',0.86,0.82),froot=fr('fold',0.86,0.22),
 ltop=fr('leg',0.25,0.02),lfoot=fr('leg',0.25,0.975),scen=fr('spear',0.40,0.5),eye=fr('head',0.25,0.36))
def Rm(deg):   # 見た目で反時計回りが正
    c,s=math.cos(math.radians(deg)),math.sin(math.radians(deg));return np.array([[c,s,0],[-s,c,0],[0,0,1.]])
def Tm(x,y): return np.array([[1,0,x],[0,1,y],[0,0,1.]])
def Sm(sx,sy): return np.array([[sx,0,0],[0,sy,0],[0,0,1.]])
def blend(dst,src,al,ox,oy):
    h,w=src.shape[:2];X0,Y0=max(ox,0),max(oy,0);X1,Y1=min(ox+w,dst.shape[1]),min(oy+h,dst.shape[0])
    if X1<=X0 or Y1<=Y0:return
    S=src[Y0-oy:Y1-oy,X0-ox:X1-ox].astype(np.float32);Al=al[Y0-oy:Y1-oy,X0-ox:X1-ox][...,None]
    dst[Y0:Y1,X0:X1]=(S*Al+dst[Y0:Y1,X0:X1].astype(np.float32)*(1-Al)).astype(np.uint8)
def draw(dst,name,M,alpha=1.0,spr=None):
    o,a=spr if spr is not None else P[name];h,w=a.shape
    c=(M@np.array([[0,w,w,0],[0,0,h,h],[1,1,1,1.]]))[:2];x0,y0=np.floor(c.min(axis=1)).astype(int)-2;x1,y1=np.ceil(c.max(axis=1)).astype(int)+2
    if x1<0 or y1<0 or x0>dst.shape[1] or y0>dst.shape[0]:return
    M2=(Tm(-x0,-y0)@M)[:2];det=abs(M[0,0]*M[1,1]-M[0,1]*M[1,0]);it=cv2.INTER_AREA if det<0.6 else cv2.INTER_LINEAR
    blend(dst,cv2.warpAffine(o,M2,(x1-x0,y1-y0),flags=it,borderMode=cv2.BORDER_REPLICATE),cv2.warpAffine(a,M2,(x1-x0,y1-y0),flags=it)*alpha,x0,y0)
def pose_points(p,sc):
    """立つための幾何：胴の中心を原点としたときの、腰と足の裏の位置"""
    B=Rm(p['body'])@Sm(sc,sc);hip=(B@np.append(PIV['hip']-PIV['tcen'],1))[:2];L=(PIV['lfoot']-PIV['ltop'])[1]*sc*p.get('legs',0.82)
    a=math.radians(p['leg']);foot=hip+np.array([math.sin(a)*-1,math.cos(a)])*L*np.array([1,1]);return hip,foot
def bird(dst,x,y,sc,p,blink=False):
    """p: body 胴の傾き / neck 首の向き(世界) / head 頭の向き(世界) / wing 翼の上下(-1〜1) / wrot 翼の回し / fold たたみ(0〜1) / leg, leg2 脚の向き(世界。0=真下、正=後ろへ)"""
    W=Tm(x,y)@Rm(p['body'])@Sm(sc,sc)@Tm(*(-PIV['tcen']))            # 胴の絵 → 世界
    sh=(W@np.append(PIV['shoulder'],1))[:2];nb=(W@np.append(PIV['neckbase'],1))[:2];hp=(W@np.append(PIV['hip'],1))[:2]
    ws=0.92*sc;f=p.get('fold',0);wv=p['wing'];wr=p.get('wrot',0)
    def wingM(v,rot,off=(0,0)): return Tm(sh[0]+off[0]*sc,sh[1]+off[1]*sc)@Rm(p['body']*0.3+rot)@Sm(ws,ws*v)@Tm(*(-PIV['wroot']))
    ls=p.get('legs',0.82)*sc
    def legM(ang,off): return Tm(hp[0]+off*sc,hp[1])@Rm(-ang)@Sm(ls,ls)@Tm(*(-PIV['ltop']))
    # 奥：翼 → 脚
    if f<1: draw(dst,'wingF',wingM(p.get('wingF',wv)*0.96,wr+6,(14,-4)),alpha=1-f)
    draw(dst,'legF',legM(p.get('leg2',p['leg']),10),spr=P['legF'])
    # 槍（首の向こう側を通す）→ 首 → 胴
    Nw=Tm(*nb)@Rm(p['neck'])@Sm(sc,sc)@Tm(*(-PIV['nbase']))
    sp_at=(Nw@np.append(PIV['nbase']+(PIV['ntip']-PIV['nbase'])*0.22,1))[:2];SPM=Tm(*sp_at)@Rm(p['body']-48)@Sm(sc*0.80,sc*0.80)@Tm(*(-PIV['scen']))
    draw(dst,'spear',SPM)
    draw(dst,'neck',Nw)
    draw(dst,'torso',W)
    # 槍の手前側（首から出た穂先のほう）をもう一度、首の上に重ねる
    so,sa=P['spear'];cut=int(PIV['scen'][0]+10);sa2=sa.copy();sa2[:, :cut]=0
    draw(dst,'spear',SPM,spr=(so,sa2))
    draw(dst,'leg',legM(p['leg'],-6))
    nt=(Nw@np.append(PIV['ntip'],1))[:2]
    ho,ha=P['head']
    if blink: ho=ho.copy();cv2.ellipse(ho,tuple(PIV['eye'].astype(int)),(13,10),0,0,360,(250,250,250),-1,cv2.LINE_AA)
    draw(dst,'head',Tm(*nt)@Rm(p['head'])@Sm(sc,sc)@Tm(*(-PIV['hcen'])),spr=(ho,ha))
    # 手前の翼／たたんだ翼
    if f<1: draw(dst,'wingN',wingM(wv,wr),alpha=1-f)
    if f>0: draw(dst,'fold',Tm(sh[0],sh[1])@Rm(p['body']+p.get('frot',0))@Sm(sc*0.80,sc*0.80)@Tm(*(-PIV['froot'])),alpha=f)
    h_,w_=P['spear'][1].shape;return dict(s0=(SPM@np.array([6,h_/2,1.]))[:2],s1=(SPM@np.array([w_-6,h_/2,1.]))[:2],neck=nt,sh=sh)
FLY=dict(body=4,neck=2,head=-4,wing=1,wrot=0,leg=82,leg2=86,fold=0)
GLIDE=dict(body=6,neck=4,head=-3,wing=0.28,wrot=-4,leg=80,leg2=84,fold=0)
FLARE=dict(body=50,neck=64,head=-2,wing=1.0,wrot=-22,leg=10,leg2=18,fold=0)
TOUCH=dict(body=40,neck=70,head=-6,wing=0.9,wrot=-26,leg=-3,leg2=3,fold=0)
STAND=dict(body=30,neck=78,head=-3,wing=0.35,wrot=-6,leg=0,leg2=0,fold=1)
def mix(a,b,k): return {q:a[q]*(1-k)+b[q]*k for q in a}
if __name__=='__main__':
    bg=np.full((560,2500,3),(240,208,134),np.uint8)
    for i,(nm,p) in enumerate((('fly up',FLY),('fly down',dict(FLY,wing=-0.8)),('glide',GLIDE),('flare',FLARE),('touch',TOUCH),('stand',STAND))):
        bird(bg,220+i*410,300,0.62,p);cv2.putText(bg,nm,(120+i*410,540),cv2.FONT_HERSHEY_SIMPLEX,0.8,(40,40,40),2)
    cv2.imwrite('rig_poses.jpg',bg)
