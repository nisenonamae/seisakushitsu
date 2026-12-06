"""lab/jissen-3/kuchi：ChatGPT の 3 枚（上の頭・下あご・口の中）を、完成図に合わせて組み、あごを回す（2026-12-06）。
見えている所は完成図（../moto/kansei.png）を使う。ChatGPT の絵から使うのは、下あごと口の中だけ。"""
import numpy as np,cv2,subprocess,os
M=cv2.imread('../moto/kansei.png').astype(np.float32);H,W=M.shape[:2]
I1,I2,I3=[cv2.imread(f'moto/{n}.png') for n in ('01_ue_no_atama','02_shita_ago','03_kuchi_no_naka')]
print('大きさ',[i.shape[:2] for i in (I1,I2,I3)],'完成図',(H,W))
key=lambda im:~((im[...,1].astype(int)>170)&(im[...,0]<110)&(im[...,2]<110))
roi=np.zeros((H,W),bool);roi[280:620,1300:1770]=True
def mark(im,cx,cy):                                 # 印（黒い四角）の重心
    b=(im[cy-40:cy+40,cx-40:cx+40].sum(-1)<120);ys,xs=np.where(b);return xs.mean()+cx-40,ys.mean()+cy-40
S=cv2.imread('../moto/kansei_shirushi.png');P=[(40,40),(887,40),(1734,40),(40,847),(887,847),(1734,847)]
for n,im in (('上の頭',I1),('下あご',I2),('口の中',I3)):
    d=[np.hypot(*(np.array(mark(im,*p))-np.array(mark(S,*p)))) for p in P];print(n,'印のずれ（画素）最大',round(max(d),2))
fgM=key(S);a1=key(I1)
d1=np.abs(I1.astype(np.float32)-S.astype(np.float32)).mean(-1);keep=a1&fgM&~roi;print('上の頭：頭の外（体・脚）で、完成図と 12 より大きく違う画素',round(float((d1[keep]>12).mean()*100),2),'%')
dh=a1&fgM&roi;print('上の頭：頭のまわりで、完成図と 12 より大きく違う画素',round(float((d1[dh]>12).mean()*100),2),'%／消された（下あご）画素',int((fgM&~a1&roi).sum()))
# 層：上の頭＝完成図から「画像 1 で消された所」を抜く。下あご・口の中＝緑を抜く
def layer(im,m):
    a=cv2.GaussianBlur((m&roi).astype(np.float32),(0,0),.8);rgb=im.astype(np.float32).copy();g=rgb[...,1];lim=np.maximum(rgb[...,0],rgb[...,2])*1.05;rgb[...,1]=np.minimum(g,lim);return rgb,a
jawRGB,jawA=layer(I2,key(I2));inRGB,inA=layer(I3,key(I3))
cut=fgM&~a1&roi;cut=cv2.morphologyEx(cut.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5),np.uint8)).astype(bool);upA=cv2.GaussianBlur((fgM&~cut).astype(np.float32),(0,0),.8)
FGS=cv2.GaussianBlur(fgM.astype(np.float32),(0,0),1.0);HG=(1385.,425.);ML=np.float32([(1697,418),(1688,462),(1655,488),(1600,497),(1550,492),(1510,478),(1478,455),(1462,420),(1458,395)])
BG=np.float32([176,217,234])
def rot(pts,deg):
    t=np.radians(deg);d=pts-np.float32(HG);return np.float32(HG)+np.stack([d[:,0]*np.cos(t)-d[:,1]*np.sin(t),d[:,0]*np.sin(t)+d[:,1]*np.cos(t)],-1)
def frame(deg,dy=62):
    R=cv2.getRotationMatrix2D(HG,-deg,1.0);jr=cv2.warpAffine(jawRGB,R,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);ja=cv2.warpAffine(jawA,R,(W,H),flags=cv2.INTER_LINEAR)
    ja=ja*(FGS+(1-FGS)*min(1,deg/6))          # 口を閉じているときは、完成図の輪かくの外へ歯が出ないように
    wedge=np.zeros((H,W),np.uint8)
    if deg>.3:cv2.fillPoly(wedge,[np.concatenate([ML,rot(ML,deg)[::-1]]).astype(np.int32)],1);wedge=cv2.dilate(wedge,np.ones((9,9),np.uint8))
    T=np.float32([[1,0,0],[0,1,dy]]);ir=cv2.warpAffine(inRGB,T,(W,H));ia=cv2.warpAffine(inA,T,(W,H))*cv2.GaussianBlur(wedge.astype(np.float32),(0,0),1)
    out=np.broadcast_to(BG,M.shape).copy()
    for rgb,a in ((ir,ia),(jr,ja),(M,upA)):out=out*(1-a[...,None])+rgb*a[...,None]
    return out
f0=frame(0);ref=np.where(fgM[...,None],M,BG);dd=np.abs(f0-ref).mean(-1)[280:620,1300:1770];print('口を閉じた姿と完成図の差：頭のまわりで 12 より大きく違う画素',round(float((dd>12).mean()*100),2),'%')
os.makedirs('out',exist_ok=True);c=lambda im:np.clip(im[90:640,1130:1774],0,255).astype(np.uint8)
cv2.imwrite('out/kuchi_4段.png',np.hstack([c(frame(d)) for d in (0,10,20,30)]))
cv2.imwrite('out/tojita_hikaku.png',np.hstack([c(ref),c(f0)]))
N=60;p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','644x550','-r','30','-i','-','-pix_fmt','yuv420p','out/kuchi.mp4'],stdin=subprocess.PIPE)
for f in range(N*2):
    u=(f%N)/N;e=np.clip(np.sin(np.pi*np.clip((u-.1)/.8,0,1)),0,1)**1.2;p.stdin.write(c(frame(24*e)).tobytes())
p.stdin.close();p.wait()
