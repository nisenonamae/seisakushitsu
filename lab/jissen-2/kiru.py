"""lab/jissen-2：ChatGPT の部品シート（緑の背景）を、部品ごとの透明な PNG に切り分ける。
使い方： python3 kiru.py moto/sheet.png parts/   （元の画像は読むだけ）"""
import sys,json,numpy as np
from PIL import Image
from scipy import ndimage as ndi
src,out=sys.argv[1],sys.argv[2]
im=np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
r,g,b=im[...,0],im[...,1],im[...,2]
# 緑の強さ：g が r・b よりどれだけ大きいか。0＝部品、1＝背景
k=np.clip((g-np.maximum(r,b))/110.0,0,1)
alpha=1-k
alpha=np.where(alpha>0.92,1,np.where(alpha<0.08,0,alpha))
# ふちの緑かぶりを取る：g を r・b の大きい方まで下げる（半透明の所だけ強く）
g2=np.where(g>np.maximum(r,b),np.maximum(r,b)*(1-alpha)+g*alpha*0+np.minimum(g,np.maximum(r,b)),g)
rgba=np.dstack([r,g2,b,alpha*255]).astype(np.uint8)
lab,n=ndi.label(alpha>0.5)
info=[]
for i in range(1,n+1):
    ys,xs=np.where(lab==i); area=len(ys)
    if area<150: continue
    y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max(); p=6
    y0,x0=max(0,y0-p),max(0,x0-p); y1,x1=min(im.shape[0]-1,y1+p),min(im.shape[1]-1,x1+p)
    m=ndi.binary_dilation(lab==i,iterations=4)[y0:y1+1,x0:x1+1]
    piece=rgba[y0:y1+1,x0:x1+1].copy(); piece[...,3]=np.where(m,piece[...,3],0)
    info.append(dict(i=len(info),x=int(x0),y=int(y0),w=int(x1-x0+1),h=int(y1-y0+1),area=int(area)))
    Image.fromarray(piece).save(f"{out}/p{len(info)-1:02d}.png")
json.dump(dict(size=[im.shape[1],im.shape[0]],parts=info),open(out+'/parts.json','w'),indent=1)
for q in info: print(q)
