"""lab/jissen-3：完成図 1 枚（moto/kansei.png）だけから、「皮ふが伸びる」動かし方（スキニング）用の層を作る。
ChatGPT の部品シートは使わない。切るのは脚の先の方だけで、付け根は切らずに、胴とつながったまま伸ばす。
出す物：layers/body.png（胴・頭。脚の下を埋めた物）／leg_*.png（脚 4 本。完成図と同じ大きさの透明画像）／rig.json"""
import cv2,json,numpy as np
M=cv2.imread('moto/kansei.png');H,W=M.shape[:2];B,G,R=[M[...,i].astype(int) for i in range(3)]
k=np.clip((G-np.maximum(R,B))/110.0,0,1);A=1-k;A=np.where(A>0.92,1,np.where(A<0.08,0,A));F=A>0.5
G2=np.minimum(G,np.maximum(R,B));rgb=np.dstack([B,G2,R]).astype(np.uint8)          # ふちの緑かぶりを取る
yy,xx=np.mgrid[0:H,0:W]
dark=F&(R<128)                                   # 奥の脚（暗い）
pink=F&(R>178)&(R-B>55)                          # 腹・つま先のピンク
def comp(mask,seed):
    n,lab=cv2.connectedComponents(mask.astype(np.uint8));l=lab[seed[1],seed[0]];assert l>0,seed;return lab==l
# 手前の脚：明るい紫で、決めた高さより下。腹のピンク（つま先より上）は入れない
def near(x0,x1,ycut,seed):
    m=F&~dark&(xx>=x0)&(xx<=x1)&(yy>=ycut)&~(pink&(yy<735));m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5),np.uint8))>0
    c=comp(m,seed);c=cv2.dilate(c.astype(np.uint8),np.ones((5,5),np.uint8))>0;return c&F&~dark|(c&pink&(yy>=735))
def far(x0,x1,ycut,seed):
    m=F&(xx>=x0)&(xx<=x1)&((dark&(yy>=ycut))|(yy>765));m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))>0;return m
LEG={'leg_front_near':dict(m=near(880,1165,470,(980,700)),hip=[1020,455],knee=[985,655],blend=[430,600]),
     'leg_hind_near': dict(m=near(100,330,470,(215,700)),hip=[250,450],knee=[215,650],blend=[430,600]),
     'leg_front_far': dict(m=far(1040,1290,560,(1180,720)),hip=[1170,520],knee=[1165,690],blend=[540,640]),
     'leg_hind_far':  dict(m=far(280,520,600,(400,740)),hip=[400,560],knee=[385,700],blend=[600,680])}
rig=dict(size=[W,H],ground=817,legs={})
allnear=LEG['leg_front_near']['m']|LEG['leg_hind_near']['m']
SEED={'leg_front_far':(1180,720),'leg_hind_far':(400,740)}
for n in ('leg_front_far','leg_hind_far'):LEG[n]['m']=comp(LEG[n]['m']&~cv2.dilate(allnear.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool),SEED[n])&F
allfar=LEG['leg_front_far']['m']|LEG['leg_hind_far']['m']
for n,L in LEG.items():
    m=L['m'];img=np.dstack([rgb,(A*255*m).astype(np.uint8)])
    if 'far' in n:   # 奥の脚：手前の脚・胴に隠れていた側へ、同じ色を広げておく（手前の脚が動いて見えた時のため）
        ys,xs=np.where(m);y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max()
        hole=np.zeros((H,W),bool);hole[y0:y1+1,max(0,x0-80):x1+1]=True;hole&=cv2.dilate(allnear.astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool)&~m
        X0,X1,Y0,Y1=max(0,x0-110),min(W,x1+50),max(0,y0-90),min(H,y1+10);filled=rgb.copy()
        filled[Y0:Y1,X0:X1]=cv2.inpaint(rgb[Y0:Y1,X0:X1],(~cv2.erode(m.astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool))[Y0:Y1,X0:X1].astype(np.uint8)*255,5,cv2.INPAINT_TELEA)
        a=np.where(m,A*255,np.where(hole,255,0)).astype(np.uint8);img=np.dstack([np.where((m|hole)[...,None],filled,0),a])
    else:            # 手前の脚：上の端をぼかして、胴にとけこませる（付け根は切らない）
        f=np.clip((yy-L['blend'][0]+40)/60.0,0,1);img[...,3]=(img[...,3]*f).astype(np.uint8)
    ys,xs=np.where(img[...,3]>0);bb=[int(xs.min())-4,int(ys.min())-4,int(xs.max())+5,int(ys.max())+5]
    cv2.imwrite(f'layers/{n}.png',img[bb[1]:bb[3],bb[0]:bb[2]]);rig['legs'][n]=dict(box=bb,hip=L['hip'],knee=L['knee'],blend=L['blend'],foot=[int(xs[ys>ys.max()-30].mean()),int(ys.max())])
# 胴の層：完成図から、奥の脚を抜き、手前の脚の「胴より下の所」を抜く。手前の脚に隠れていた胴は、まわりの色で埋める
under={'leg_front_near':[(905,655),(1150,585)],'leg_hind_near':[(110,560),(300,612)]}     # 脚の後ろを通る、胴の下の線（目で決めた）
body_a=(A*255).astype(np.uint8);fill=np.zeros((H,W),bool)
for n,((xa,ya),(xb,yb)) in under.items():
    m=LEG[n]['m'];line=ya+(yb-ya)*(xx-xa)/(xb-xa);core=m&(yy>LEG[n]['blend'][0]+25)
    fill|=core&(yy<=line)
dl=lambda m,k:cv2.dilate(m.astype(np.uint8),np.ones((k,k),np.uint8))>0
cut=np.zeros((H,W),bool)
for n,((xa,ya),(xb,yb)) in under.items():
    m=LEG[n]['m'];line=ya+(yb-ya)*(xx-xa)/(xb-xa);cut|=dl(m&(yy>LEG[n]['blend'][0]+25),7)&(yy>line)
cut|=dl(allfar,7)&~(F&~dark&~pink&~allnear&(yy<700))
body_a[cut]=0;body_a[yy>705]=0
# 埋める所の色は、胴の色だけから取る（奥の脚・手前の脚の先・背景を、色の出どころから外す）
unknown=fill|dl(allfar,9)|dl(allnear&(yy>600),9)|~F
X0,X1,Y0,Y1=60,1320,380,760;brgb=rgb.copy();brgb[Y0:Y1,X0:X1]=cv2.inpaint(rgb[Y0:Y1,X0:X1],unknown[Y0:Y1,X0:X1].astype(np.uint8)*255,7,cv2.INPAINT_TELEA)
brgb=np.where((fill|cut)[...,None],brgb,rgb)
cv2.imwrite('layers/body.png',np.dstack([brgb,body_a]))
json.dump(rig,open('layers/rig.json','w'),indent=1)
# 確かめ：重ね直した絵が、完成図と同じか
C=np.zeros((H,W,3),np.float32);Ca=np.zeros((H,W),np.float32)
def over(img,x,y):
    global C,Ca
    h,w=img.shape[:2];a=img[...,3:4].astype(np.float32)/255;C[y:y+h,x:x+w]=C[y:y+h,x:x+w]*(1-a)+img[...,:3]*a;Ca[y:y+h,x:x+w]=np.maximum(Ca[y:y+h,x:x+w],a[...,0])
for n in ['leg_hind_far','leg_front_far']:
    b=rig['legs'][n]['box'];over(cv2.imread(f'layers/{n}.png',cv2.IMREAD_UNCHANGED),b[0],b[1])
over(cv2.imread('layers/body.png',cv2.IMREAD_UNCHANGED),0,0)
for n in ['leg_hind_near','leg_front_near']:
    b=rig['legs'][n]['box'];over(cv2.imread(f'layers/{n}.png',cv2.IMREAD_UNCHANGED),b[0],b[1])
d=np.abs(C-rgb.astype(np.float32)).max(axis=2);d[~F]=0
print('形の中の画素',int(F.sum()),'／色が 8 より大きく違う画素',int((d>8).sum()),'／抜けた画素',int((F&(Ca<0.5)).sum()))
for n,v in rig['legs'].items():print(n,v)
bg=np.full((H,W,3),(176,217,234),np.float32)
def show(img,x,y,canvas):
    h,w=img.shape[:2];a=img[...,3:4].astype(np.float32)/255;canvas[y:y+h,x:x+w]=canvas[y:y+h,x:x+w]*(1-a)+img[...,:3]*a
sh=np.full((H*2,W,3),(176,217,234),np.float32);show(cv2.imread('layers/body.png',cv2.IMREAD_UNCHANGED),0,0,sh)
for i,n in enumerate(rig['legs']):
    b=rig['legs'][n]['box'];show(cv2.imread(f'layers/{n}.png',cv2.IMREAD_UNCHANGED),120+i*420,H+300,sh)
cv2.imwrite('out/layers_胴と脚の層.png',cv2.resize(sh,None,fx=.55,fy=.55,interpolation=cv2.INTER_AREA).astype(np.uint8))
