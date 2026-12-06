"""lab/jissen-3：切り分けた部品を、完成図（moto/kansei.png）に重なる場所と大きさへ、自動で合わせる。
部品ごとに、大きさを変えながら完成図の上をずらし、色の差（部品の形の中だけ）がいちばん小さい所を採る。
出す物：rig_auto.json（部品ごとの 置き場所 x,y・倍率 s・合い具合）／out/awase_*.png（確かめ用）"""
import json,cv2,numpy as np
ID={0:'head',1:'body',2:'ear_near',3:'ear_far',4:'jaw',5:'eye_closed',6:'leg_front_near',7:'leg_front_far',8:'leg_hind_near',9:'leg_hind_far',10:'tail'}
REG={'body':(40,60,1300,760),'head':(1100,60,1774,640),'jaw':(1150,300,1774,640),'ear_near':(1230,60,1470,280),'ear_far':(1300,60,1500,240),
     'leg_hind_near':(60,380,560,887),'leg_front_near':(800,380,1160,887),'leg_hind_far':(230,480,600,887),'leg_front_far':(1000,480,1330,887),'tail':(40,200,280,620)}
M=cv2.imread('moto/kansei.png').astype(np.float32);D=2
Ms=cv2.resize(M,None,fx=1/D,fy=1/D,interpolation=cv2.INTER_AREA)
out={}
for i,name in ID.items():
    p=cv2.imread(f'parts/p{i:02d}.png',cv2.IMREAD_UNCHANGED)
    if name=='eye_closed':out[name]=dict(i=i,x=1456-p.shape[1]/2,y=246-p.shape[0]/2+4,s=1.0,err=None);continue
    x0,y0,x1,y1=[v//D for v in REG[name]];R=Ms[y0:y1,x0:x1];best=None
    for s in np.arange(0.7,1.45,0.03):
        w,h=int(p.shape[1]*s/D),int(p.shape[0]*s/D)
        if w<8 or h<8 or w>=R.shape[1] or h>=R.shape[0]:continue
        q=cv2.resize(p,(w,h),interpolation=cv2.INTER_AREA);t=q[...,:3].astype(np.float32);m=(q[...,3]>128).astype(np.float32);m3=cv2.merge([m,m,m])
        r=cv2.matchTemplate(R,t,cv2.TM_SQDIFF,mask=m3)/max(1,m.sum()*3)
        mn,_,loc,_=cv2.minMaxLoc(r)
        if best is None or mn<best[0]:best=(mn,s,(loc[0]+x0)*D,(loc[1]+y0)*D)
    out[name]=dict(i=i,x=float(best[2]),y=float(best[3]),s=round(float(best[1]),3),err=round(float(best[0])**.5,1));print(name,out[name])
json.dump(out,open('rig_auto.json','w'),indent=1)
# 確かめ：重ねた絵（奥から手前へ）
order=["tail","leg_hind_far","leg_front_far","body","leg_hind_near","leg_front_near","ear_far","jaw","head","ear_near"]
C=np.zeros((887,1774,4),np.float32)
for n in order:
    o=out[n];p=cv2.imread(f"parts/p{o['i']:02d}.png",cv2.IMREAD_UNCHANGED).astype(np.float32);q=cv2.resize(p,None,fx=o['s'],fy=o['s'],interpolation=cv2.INTER_AREA)
    x,y=int(o['x']),int(o['y']);h,w=q.shape[:2];h=min(h,887-y);w=min(w,1774-x);a=q[:h,:w,3:4]/255
    C[y:y+h,x:x+w,:3]=C[y:y+h,x:x+w,:3]*(1-a)+q[:h,:w,:3]*a;C[y:y+h,x:x+w,3:4]=np.maximum(C[y:y+h,x:x+w,3:4],a*255)
bg=np.full((887,1774,3),(176,217,234),np.float32);a=C[...,3:4]/255;comp=bg*(1-a)+C[...,:3]*a
mk=((M[...,1]-np.maximum(M[...,0],M[...,2]))<60);mast=np.where(mk[...,None],M,bg)
both=np.vstack([mast,comp]);cv2.imwrite('out/awase_上が完成図_下が部品.png',cv2.resize(both,None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA))
sa=mk;sb=C[...,3]>128;print('影絵の重なり（IoU）',round(float((sa&sb).sum()/(sa|sb).sum()),3))
ov=np.zeros((887,1774,3),np.uint8)+255;ov[sa&sb]=(190,190,190);ov[sa&~sb]=(60,60,230);ov[~sa&sb]=(230,140,40);cv2.imwrite('out/awase_影絵の差.png',cv2.resize(ov,None,fx=.6,fy=.6))
