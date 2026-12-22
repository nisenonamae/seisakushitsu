# 幻灯機の部屋の絵（zenza_heya2.png）から、映写機をシンプルな形に描き直した絵（zenza_heya3.png）を作る
# 作り手・12月22日「シンプルに（映写機の平らな絵を見本に）」「光と噛み合ってない」「プロジェクターだとすぐ分かる上の何かがない」→ 1色の影の形・上にリール2つ・光のすじは口から輪への接線で引き直し
import cv2, numpy as np, math
A='/home/claude/notion-daily/roadmap/apps/seisakushitsu/videos/pine6tf8zd9yt/ai/'
src=cv2.imread(A+'zenza_heya2.png'); im=src.copy(); f=im.astype(np.float32); HH,WW=im.shape[:2]
WALL=np.array((78,35,65),np.uint8); BODY=(36,20,30); BEAM=np.array((112,125,170),np.uint8); L=cv2.LINE_AA
cir=(1366,380,233); Y0,Y1=466,614
def tang(p,sgn):
    dx,dy=cir[0]-p[0],cir[1]-p[1]; d=math.hypot(dx,dy); a=math.atan2(dy,dx)+sgn*math.asin(cir[2]/d); l=math.sqrt(d*d-cir[2]**2); return (p[0]+l*math.cos(a),p[1]+l*math.sin(a))
poly=np.array([(851,Y0),tang((851,Y0),-1),(cir[0],cir[1]),tang((851,Y1),1),(851,Y1)],np.int32)
new=np.zeros((HH,WW),np.uint8); cv2.fillPoly(new,[poly],255,L)
reg=np.zeros((HH,WW),np.uint8); cv2.fillPoly(reg,[np.array([(700,300),(cir[0],cir[1]-cir[2]-40),(cir[0],cir[1]+cir[2]+40),(700,660)],np.int32)],255); cv2.circle(reg,cir[:2],cir[2]+12,0,-1)
qb=np.zeros((HH,WW),bool); qb[540:720,980:1160]=True
beamish=np.linalg.norm(f-BEAM.astype(np.float32),axis=2)<48; wallish=np.linalg.norm(f-WALL.astype(np.float32),axis=2)<30
cream=(f[...,2]>215)&(f[...,1]>180)&(f[...,0]>130)&~qb
toi=(np.linalg.norm(f-BEAM.astype(np.float32),axis=2)>80)&(np.linalg.norm(f-WALL.astype(np.float32),axis=2)>80)
mamoru=cv2.dilate(cv2.morphologyEx((qb&toi).astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8)),np.ones((5,5),np.uint8))>0          # 羽ペンとインクつぼは触らない
old=cv2.dilate(((reg>0)&(beamish|cream)).astype(np.uint8),np.ones((7,7),np.uint8))>0; old&=(reg>0)&~mamoru
ok=((old|wallish)&(reg>0)&~mamoru)
e=cv2.GaussianBlur(new,(0,0),0.8).astype(np.float32)[...,None]/255
im=np.where(ok[...,None],(WALL*(1-e)+BEAM*e).astype(np.uint8),im)
im[160:673,492:851]=WALL; im[478:616,297:380]=src[478:616,294:295]
m=np.zeros((HH,WW),np.uint8)
def rr(x0,y0,x1,y1,r):
    cv2.rectangle(m,(x0+r,y0),(x1-r,y1),255,-1); cv2.rectangle(m,(x0,y0+r),(x1,y1-r),255,-1)
    for cx,cy in ((x0+r,y0+r),(x1-r,y0+r),(x0+r,y1-r),(x1-r,y1-r)): cv2.circle(m,(cx,cy),r,255,-1,L)
rr(378,432,692,673,20); cv2.rectangle(m,(378,640),(692,673),255,-1)
cv2.rectangle(m,(690,497),(770,583),255,-1); cv2.fillPoly(m,[np.array([(764,503),(851,Y0-4),(851,Y1+4),(764,577)],np.int32)],255,L)
REEL=[((452,338),78),((612,312),104)]
for (cx,cy),r in REEL: cv2.line(m,(535,445),(cx,cy),255,24,L); cv2.circle(m,(cx,cy),r,255,-1,L)
for (cx,cy),r in REEL:
    for i in range(6): a=i*math.pi/3+0.3; cv2.circle(m,(int(cx+r*0.58*math.cos(a)),int(cy+r*0.58*math.sin(a))),int(r*0.2),0,-1,L)
    cv2.circle(m,(cx,cy),int(r*0.09),0,-1,L)
a=cv2.GaussianBlur(m,(0,0),0.7).astype(np.float32)[...,None]/255
im=(im*(1-a)+np.array(BODY,np.float32)*a).astype(np.uint8)
cv2.circle(im,(455,560),30,(64,40,62),-1,L); cv2.circle(im,(455,560),13,BODY,-1,L)
cv2.imwrite(A+'zenza_heya3.png',im); print('zenza_heya3.png')
