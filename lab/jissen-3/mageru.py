"""lab/jissen-3：脚を「回す」のでなく「曲げる」試し（手前の前脚 1 本だけ）。
完成図 1 枚だけを使う。付け根は胴に貼りついたまま（重み 0）、下へ行くほど大きく動く（重み 1）。
上の段＝切って回す（前のやり方）／下の段＝曲げる。角度は左から -22・-11・0・+11・+22 度（＋＝足先が前）。"""
import cv2,numpy as np
from scipy.interpolate import griddata
M=cv2.imread('moto/kansei.png').astype(np.float32);H,W=M.shape[:2]
b,g,r=M[...,0],M[...,1],M[...,2];fg=(g-np.maximum(r,b))<60
# 手前の前脚の「胴から下に出ている所」：腹の線より下で、背景でも、腹のピンクでも、奥の脚の暗い色でもない所
yy,xx=np.mgrid[0:H,0:W]
pink=(r>185)&(g<135);dark=(r<128)
reg=(xx>870)&(xx<1160)&(yy>500)&(yy<840)
cand=(fg&reg&~dark&~((pink)&(yy<760))).astype(np.uint8)
n,lab=cv2.connectedComponents(cand);L=(lab==lab[700,960])
L=cv2.morphologyEx(L.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)).astype(bool)
print('脚の画素',int(L.sum()),'範囲',xx[L].min(),yy[L].min(),xx[L].max(),yy[L].max())
# 下地：完成図から、その脚を消して、まわりの色で埋める
hole=cv2.dilate(L.astype(np.uint8),np.ones((7,7),np.uint8))
base=cv2.inpaint(M.astype(np.uint8),hole,9,cv2.INPAINT_TELEA).astype(np.float32)
# 埋めた所のうち、腹の線より下は「何も無い」（背景）にする：奥の脚は元のまま残る
bb,bg_,br=base[...,0],base[...,1],base[...,2]
P=np.array([985.,470.]);E=np.array([962.,668.])           # 肩・ひじ（Claude が完成図を見て置いた）
def sm(a,b_,x):t=np.clip((x-a)/(b_-a),0,1);return t*t*(3-2*t)
# 脚の層：脚そのもの＋肩のまわりの胴（上へ行くほど薄くなる）
sh=fg&(xx>880)&(xx<1150)&(yy>430)&(yy<=L.nonzero()[0].min()+40)&~pink&~dark
layerA=np.where(L,1.0,np.where(sh,sm(440,560,yy),0)).astype(np.float32)
layerA=cv2.GaussianBlur(layerA,(0,0),1.2)
def rot(p,c,a):ca,sa=np.cos(a),np.sin(a);d=p-c;return c+np.stack([d[...,0]*ca-d[...,1]*sa,d[...,0]*sa+d[...,1]*ca],-1)
def bend(deg,elb):
    a=-np.radians(deg)                       # ＋＝足先が前（右）へ：画面では反時計回り
    gx,gy=np.meshgrid(np.arange(840,1200,6.),np.arange(420,860,6.));src=np.stack([gx,gy],-1)
    w1=sm(470,610,gy)[...,None];w2=sm(640,700,gy)[...,None]
    ang1=a*w1[...,0]
    d=src-P;ca,sa=np.cos(ang1),np.sin(ang1);p1=P+np.stack([d[...,0]*ca-d[...,1]*sa,d[...,0]*sa+d[...,1]*ca],-1)
    E1=rot(E[None,None],P,a)[0,0];ang2=np.radians(elb)*w2[...,0]
    d=p1-E1;ca,sa=np.cos(ang2),np.sin(ang2);p2=E1+np.stack([d[...,0]*ca-d[...,1]*sa,d[...,0]*sa+d[...,1]*ca],-1)
    ty,tx=np.mgrid[380:887,760:1300].astype(np.float32)
    mp=griddata(p2.reshape(-1,2),src.reshape(-1,2),(tx,ty),method='linear')
    mx=np.nan_to_num(mp[...,0],nan=-1).astype(np.float32);my=np.nan_to_num(mp[...,1],nan=-1).astype(np.float32)
    col=cv2.remap(M,mx,my,cv2.INTER_LINEAR,borderValue=0);al=cv2.remap(layerA,mx,my,cv2.INTER_LINEAR,borderValue=0)[...,None]
    o=base.copy();o[380:887,760:1300]=o[380:887,760:1300]*(1-al)+col*al;return o
def rigid(deg):
    a=-np.radians(deg);o=base.copy()
    Mt=cv2.getRotationMatrix2D((float(P[0]),float(P[1])),-np.degrees(a),1.0)
    col=cv2.warpAffine(M,Mt,(W,H));al=cv2.warpAffine(L.astype(np.float32),Mt,(W,H))[...,None]
    return o*(1-al)+col*al
def key(im):
    k=((im[...,1]-np.maximum(im[...,0],im[...,2]))>60)[...,None];return np.where(k,np.float32([176,217,234]),im)
A=[-22,-11,0,11,22];crop=lambda im:key(im)[330:870,720:1330]
top=np.hstack([crop(rigid(d)) for d in A]);bot=np.hstack([crop(bend(d,max(0,-d)*0.9+ (8 if d>0 else 0))) for d in A])
cv2.imwrite('out/mage_上が回す_下が曲げる.png',cv2.resize(np.vstack([top,bot]),None,fx=.62,fy=.62,interpolation=cv2.INTER_AREA).astype(np.uint8))
full=np.hstack([key(bend(-22,18)),key(bend(22,6))]);cv2.imwrite('out/mage_全身.png',cv2.resize(full,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA).astype(np.uint8))
