"""lab/jissen-3：完成図 1 枚から、脚 4 本を「曲げる」方式でつないだカバ（歩きの試し用）。
元の絵は moto/kansei.png だけ。ChatGPT の JSON（ugoki.json）の歩きの角度を、そのまま入れる。
関節の位置・重みの範囲・隠れた所の埋め方は、Claude が完成図を見て決めた値（＝まだ仮の物）。"""
import cv2,numpy as np,json
from scipy.interpolate import griddata,CubicSpline
M=cv2.imread('moto/kansei.png').astype(np.float32);H,W=M.shape[:2]
b,g,r=M[...,0],M[...,1],M[...,2];fg=(g-np.maximum(r,b))<60
M[...,1]=np.where(fg,np.minimum(g,np.maximum(r,b)+6),g);b,g,r=M[...,0],M[...,1],M[...,2]      # ふちの緑かぶりを取る
from scipy import ndimage as ndi
core=cv2.erode(fg.astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool)
_,idx=ndi.distance_transform_edt(~core,return_indices=True);MF=M[idx[0],idx[1]]                  # 体の外とふちを、いちばん近い体の中の色で埋めた絵
yy,xx=np.mgrid[0:H,0:W];pink=(r>185)&(g<135);dark=(r<128)&fg
def sm(a,b_,x):t=np.clip((x-a)/(b_-a),0,1);return t*t*(3-2*t)
def cc(mask,seed):
    n,lab=cv2.connectedComponents(mask.astype(np.uint8));m=lab==lab[seed[1],seed[0]];return cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((7,7),np.uint8)).astype(bool)
# 胴から下に出ている所（脚の自由な部分）
NF=cc(fg&(xx>870)&(xx<1160)&(yy>500)&(yy<840)&~dark&~(pink&(yy<760)),(960,700))      # 手前の前脚
NH=cc(fg&(xx>95)&(xx<470)&(yy>560)&(yy<840)&~dark&~(pink&(yy<760)),(200,720))       # 手前の後ろ脚
FF=cc((dark|(pink&(yy>750)&fg))&(xx>1056)&(xx<1290)&(yy>470),(1170,720))                                  # 奥の前脚
FH=cc((dark|(pink&(yy>750)&fg))&(xx>292)&(xx<500)&(yy>560),(390,740))                                     # 奥の後ろ脚
for n,m in [('手前前',NF),('手前後',NH),('奥前',FF),('奥後',FH)]:print(n,int(m.sum()),xx[m].min(),yy[m].min(),xx[m].max(),yy[m].max())
# 胴の層（作り直し・2026-12-06）：下のふちを、1 本のなめらかな線（腹の下〜尻の丸み〜胸の下）で決める。
#   前の作り（脚の形どおりにくりぬく）は、脚が動いた時に、くりぬきのふちが「切れ」として見えた。
smooth=lambda m,k=11:cv2.morphologyEx(cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k))),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k))).astype(bool)
NF=smooth(NF,21);NH=smooth(NH,21);near=NF|NH;far=FF|FH       # 大きめにならす（腹のふちに沿った細いひげが、脚と一緒に動いて欠けらに見えた）
dil=lambda m,k:cv2.dilate(m.astype(np.uint8),np.ones((k,k),np.uint8)).astype(bool)
ctrl={100:455,112:500,130:548,160:590,200:616,250:632,300:641,380:647, 1000:630,1060:620,1110:606,1150:592}   # 隠れている所の線：尻の丸み／胸の下（Claude が絵を見て置いた点）
def underline(far_):
    b0=fg&~dil(near,7)&~dil(far_,7);yb=np.full(W,-1.0)
    for x in range(W):
        col=np.where(b0[:745,x])[0]
        if len(col) and not near[:,x].any():yb[x]=col.max()
    known=np.where(yb>0)[0];kx=np.array(sorted(set(known.tolist())|set(ctrl)));ky=np.array([ctrl.get(x,yb[x]) for x in kx])
    y=np.interp(np.arange(W),kx,ky);y=ndi.median_filter(y,size=15,mode='nearest')           # 1〜2 列だけ飛んだ値（細い切れこみになった）をならす
    ys=cv2.GaussianBlur(y[None].astype(np.float32),(0,0),5)[0]
    hid=dil(near,1).any(0);return np.where(cv2.dilate(hid[None].astype(np.uint8),np.ones((1,41),np.uint8))[0]>0,ys,y)      # 脚のまわりだけ、なめらかにする
ybf=underline(far)
below=fg&~dil(near,5)&(yy>ybf[None,:]+3)
FF=smooth(cc(below&(xx>1040)&(xx<1300),(1170,720)),7);FH=smooth(cc(below&(xx>285)&(xx<505),(390,740)),7);far=FF|FH
ybf=underline(far)
bodyA=fg&(yy<=ybf[None,:])
hole=(dil(near,11)|dil(far,9)).astype(np.uint8)
fill=cv2.inpaint(MF.astype(np.uint8),hole,11,cv2.INPAINT_TELEA).astype(np.float32)
bodyRGB=np.where((hole>0)[...,None],fill,MF);bodyAl=cv2.GaussianBlur(bodyA.astype(np.float32),(0,0),.8)
# 奥の脚の絵：上の方（胴に隠れる所）へ、いちばん上の色をのばしておく
def extend_up(mask,n=150):
    m=cv2.morphologyEx(mask.astype(np.uint8),cv2.MORPH_OPEN,np.ones((9,9),np.uint8)).astype(bool)
    rgb=MF.copy();al=m.astype(np.float32);ys=np.where(m.any(1))[0];top=ys.min()
    band=m[top:top+120].any(0);xs=np.where(band)[0];xl,xr=xs.min(),xs.max()
    src=np.median(MF[top+30:top+60,xl:xr+1],axis=0)                      # 上のはしの少し下の色を、列ごとに取る
    rgb[max(0,top-n):top+30,xl:xr+1]=src[None]
    # のばした所は、同じ幅のまま上へ。いちばん上は丸くする（細くすると、胸とのあいだに欠けが出た／四角いままだと角がはみ出した）
    c_=(xl+xr)/2;hw=(xr-xl)/2;ytop=top-n;cap=((xx-c_)/hw)**2+((yy-(ytop+hw*.8))/(hw*.8))**2<=1
    keep=(((np.abs(xx-c_)<=hw)&(yy>=ytop+hw*.8)&(yy<top+30))|cap).astype(np.float32)
    al=np.maximum(al*(yy>=top+30),keep)
    return rgb,cv2.GaussianBlur(al,(0,0),1.0)
LIMB={  # P＝付け根、K＝ひじ・ひざ、w1＝付け根の重み（y がここからここで 0→1）、w2＝ひじ・ひざの重み
 'leg_front_near':dict(mask=None,P=(985,470),K=(962,668),w1=(470,610),w2=(640,700),box=(800,400,1240,887),over=True),
 'leg_hind_near': dict(mask=None,P=(290,480),K=(222,650),w1=(490,630),w2=(625,690),box=(40,400,560,887),over=True),
 'leg_front_far': dict(mask=None,P=(1160,470),K=(1150,662),w1=(470,600),w2=(635,695),box=(960,330,1360,887),over=False),
 'leg_hind_far':  dict(mask=None,P=(400,490),K=(388,660),w1=(500,620),w2=(630,690),box=(200,360,600,887),over=False)}
LIMB['leg_front_far']['mask']=FF;LIMB['leg_hind_far']['mask']=FH;LIMB['leg_front_near']['mask']=NF;LIMB['leg_hind_near']['mask']=NH
DFG=cv2.distanceTransform(fg.astype(np.uint8),cv2.DIST_L2,5)          # 絵のふちからの距離
for n,L in LIMB.items():
    if L['over']:
        m=L['mask'];top=yy[m].min();xs_=np.where(m[top:top+90].any(0))[0];xl_,xr_=xs_.min(),xs_.max();y0_=L['w1'][0]-36      # 脚の上の方（90 画素ぶん）の幅で、上へ続ける（狭く取ると、脚のふちに段ができた）
        Z=fg&(xx>=xl_-14)&(xx<=xr_+14)&(yy>=y0_)&(yy<=top+40)
        za=Z*sm(y0_,y0_+34,yy)*sm(xl_-14,xl_+8,xx)*(1-sm(xr_-8,xr_+14,xx))          # 上と、胴の中の左右はぼかす。輪郭の所は、絵のふちまでそのまま
        edge=Z&(DFG<24);za=np.where(edge,np.maximum(za,sm(y0_,y0_+34,yy)),za)
        L['rgb']=MF;L['al']=cv2.GaussianBlur(np.maximum(m.astype(np.float32),za.astype(np.float32)),(0,0),1.4)
    else:L['rgb'],L['al']=extend_up(L['mask'])
def warp(L,deg,kn):
    P=np.array(L['P'],float);K=np.array(L['K'],float);x0,y0,x1,y1=L['box'];a=-np.radians(deg)
    gx,gy=np.meshgrid(np.arange(x0,x1,7.),np.arange(y0,y1,7.));src=np.stack([gx,gy],-1)
    a1=a*sm(L['w1'][0],L['w1'][1],gy);d=src-P;ca,sa=np.cos(a1),np.sin(a1);p1=P+np.stack([d[...,0]*ca-d[...,1]*sa,d[...,0]*sa+d[...,1]*ca],-1)
    dk=K-P;K1=P+np.array([dk[0]*np.cos(a)-dk[1]*np.sin(a),dk[0]*np.sin(a)+dk[1]*np.cos(a)])
    a2=np.radians(kn)*sm(L['w2'][0],L['w2'][1],gy);d=p1-K1;ca,sa=np.cos(a2),np.sin(a2);p2=K1+np.stack([d[...,0]*ca-d[...,1]*sa,d[...,0]*sa+d[...,1]*ca],-1)
    X0,Y0,X1,Y1=max(0,x0-160),max(0,y0-40),min(W,x1+160),H
    ty,tx=np.mgrid[Y0:Y1,X0:X1].astype(np.float32);mp=griddata(p2.reshape(-1,2),src.reshape(-1,2),(tx,ty),method='linear')
    mx=np.nan_to_num(mp[...,0],nan=-9).astype(np.float32);my=np.nan_to_num(mp[...,1],nan=-9).astype(np.float32)
    return (X0,Y0,X1,Y1),cv2.remap(L['rgb'],mx,my,cv2.INTER_LINEAR,borderValue=0),cv2.remap(L['al'],mx,my,cv2.INTER_LINEAR,borderValue=0)[...,None]
def pose(ang):
    """ang＝{脚の名前:(付け根, ひじ・ひざ)}。返す：カバだけの絵（BGR）と不透明度"""
    C=np.zeros((H,W,3),np.float32);A=np.zeros((H,W,1),np.float32)
    def put(box,rgb,al):
        X0,Y0,X1,Y1=box;C[Y0:Y1,X0:X1]=C[Y0:Y1,X0:X1]*(1-al)+rgb*al;A[Y0:Y1,X0:X1]=np.maximum(A[Y0:Y1,X0:X1],al)
    for n in ['leg_hind_far','leg_front_far']:put(*warp(LIMB[n],*ang.get(n,(0,0))))
    put((0,0,W,H),bodyRGB,bodyAl[...,None])
    for n in ['leg_hind_near','leg_front_near']:put(*warp(LIMB[n],*ang.get(n,(0,0))))
    return C,A
BG=np.float32([176,217,234])
def show(C,A):return C*A+BG*(1-A)
if __name__=='__main__':
    C,A=pose({});d=np.abs(show(C,A)-np.where(fg[...,None],M,BG)).mean(-1)
    print('立ち姿を組み直した絵と、完成図の差：平均',round(float(d.mean()),3),'／5 より大きく違う画素',round(float((d>5).mean()*100),2),'%')
    cv2.imwrite('out/rig_立ち姿.png',cv2.resize(show(C,A),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
    rows=[]
    for n,key in [('leg_front_near','shoulder'),('leg_hind_near','hip'),('leg_front_far','shoulder'),('leg_hind_far','hip')]:
        rows.append(np.hstack([cv2.resize(show(*pose({n:(dg,kn)})),None,fx=.27,fy=.27,interpolation=cv2.INTER_AREA) for dg,kn in [(-24,0),(-12,0),(12,0),(24,0),(0,35)]]))
    cv2.imwrite('out/rig_関節の確かめ.png',np.vstack(rows))

