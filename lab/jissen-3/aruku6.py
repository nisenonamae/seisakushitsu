"""lab/jissen-3：歩きの 6 版（2026-12-06 夜）。5 版の「1 枚の皮」は、腹が脚につられて大きく動き、動く所と動かない所の境が見えた（作り手の指摘）。
6 版＝胴（脚の下まで続きを描き足した 1 枚。脚につられて少しだけゆれる）の上に、手前の脚を重ねる。脚は付け根ほど動かない曲げ方なので、付け根に切れ目は出ない。
奥の脚（手前の脚の写し）・胸の下の線・点を置く描き方・点検は、5 版のまま。
（以下は 4・5 版の説明）歩きの 4 版＝「切らない」作り（2026-12-06）。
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
def extend2(mask,n=150):
    """奥の脚を、胴の後ろへ伸ばす。切り口のぎざぎざより下の、幅が落ち着いた高さの幅のまま、まっすぐ上へ（段を作らない）"""
    m=cv2.morphologyEx(mask.astype(np.uint8),cv2.MORPH_OPEN,np.ones((9,9),np.uint8)).astype(bool);ys=np.where(m.any(1))[0];top=int(ys.min())
    wd=np.array([m[y].sum() for y in range(top,top+90)]);y0=top+int(np.argmax(wd>=.9*np.median(wd[30:])))+4;xs_=np.where(m[y0:y0+10].any(0))[0];l0,r0=int(xs_.min()),int(xs_.max())
    rgb=rig.MF.copy();al=m.astype(np.float32);al[:y0]=0;base=np.median(rig.MF[y0:y0+6,l0:r0+1],axis=0)
    rgb[max(0,top-n):y0,l0:r0+1]=base[None];al[max(0,top-n):y0,l0:r0+1]=1
    return rgb,cv2.GaussianBlur(al,(0,0),1.0)
# 奥の脚は、手前の脚の絵を暗くして使う（完成図には、奥の脚の上半分が描かれていない。伸ばして作ると、つなぎ目に段・欠けが出た）
def far_from_near(nf,nn,nm,fm):
    def foot(m):
        yb=int(np.where(m.any(1))[0].max());c=np.where(m[yb-40:yb].any(0))[0];return (c.min()+c.max())/2,yb
    (cn,ybn),(cf,ybf_)=foot(nm),foot(fm);dx=int(round(cf-cn));dy=int(ybf_-ybn)
    band=lambda m,yb:rig.MF[yb-130:yb-70][m[yb-130:yb-70]]
    ratio=np.median(band(fm,ybf_),axis=0)/np.median(band(nm,ybn),axis=0)
    T=np.float32([[1,0,dx],[0,1,dy]]);rgb=cv2.warpAffine(np.clip(rig.MF*ratio[None,None],0,255).astype(np.float32),T,(MW,MH),borderMode=cv2.BORDER_REPLICATE)
    al=cv2.warpAffine(cv2.GaussianBlur(nm.astype(np.float32),(0,0),1.0),T,(MW,MH));
    _t=int(np.where(al.max(1)>.5)[0].min())+6;rgb[max(0,_t-140):_t]=rgb[_t][None];al[max(0,_t-140):_t]=al[_t][None]          # 写しのいちばん上を、そのまま上へ続ける（胸が持ち上がっても、上のはしが見えない）
    N=LIMB[nn];x0,y0,x1,y1=N['box']
    LIMB[nf].update(rgb=rgb,al=al,P=(N['P'][0]+dx,N['P'][1]+dy),K=(N['K'][0]+dx,N['K'][1]+dy),w1=(N['w1'][0]+dy,N['w1'][1]+dy),w2=(N['w2'][0]+dy,N['w2'][1]+dy),box=(max(0,x0+dx),y0,min(MW,x1+dx),y1))
    FOOT[nf]=(FOOT[nn][0]+dx,FOOT[nn][1]+dy);print('奥の脚＝手前の脚の写し',nf,'ずらし',dx,dy,'色の倍率',np.round(ratio,2))
def warp(L,F,a,kn,st,ank):
    x0,y0,x1,y1=L['box'];X0,Y0,X1,Y1=max(0,x0-170),max(0,y0-40),min(MW,x1+170),MH
    gx,gy=np.meshgrid(np.arange(X0,X1,dtype=np.float64),np.arange(Y0,Y1,dtype=np.float64));p=chain(L,F,np.stack([gx,gy],-1),a,kn,st,ank).astype(np.float32)
    Cc,A=okiku(np.ascontiguousarray(L['rgb'][Y0:Y1,X0:X1]),np.ascontiguousarray(L['al'][Y0:Y1,X0:X1]),p,np.ones(p.shape[:2],np.float32),X0,Y0);return (X0,Y0,X1,Y1),Cc,A[...,None]
# ---- 1 枚の皮（4 版）
EL0=lambda k:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k))
_near_raw={'leg_front_near':rig.NF,'leg_hind_near':rig.NH}
_farfree=cv2.morphologyEx((rig.fg&(rig.yy>rig.ybf[None,:]+1)&~rig.NF&~rig.NH).astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5),np.uint8)).astype(bool)   # 奥の脚の、見えている所
from scipy.interpolate import CubicHermiteSpline
YB=rig.ybf.astype(np.float64).copy();_xa=np.arange(MW)
_nc=np.where(rig.NF.any(0))[0];_nb=lambda x:int(np.where(rig.NF[:,x])[0].max());XLF=int(_nc.max())+1;YLF=float(_nb(XLF-1));SLF=float(np.clip((_nb(XLF-1)-_nb(XLF-19))/18,-1.2,-.2))   # 手前の前脚の、前のふちの下のはしと、その傾き
for _m,_xl in ((rig.FF,XLF),(rig.FH,380)):                      # 左のはし（手前の脚のかげ）は手で置いた。右のはしは、奥の脚の少し右の、絵にあるふち
    _xr=int(np.where(_m.any(0))[0].max())+14;_sl=float(np.clip((YB[_xl]-YB[_xl-12])/12,-1.2,1.2));_sr=float(np.clip((YB[_xr+12]-YB[_xr])/12,-1.2,1.2))
    YB[_xl:_xr+1]=CubicHermiteSpline([_xl,_xr],[YLF if _xl==XLF else YB[_xl],YB[_xr]],[SLF if _xl==XLF else _sl,_sr])(_xa[_xl:_xr+1])
_inr=np.zeros(MW,bool)
for _m,_xl in ((rig.FF,XLF),(rig.FH,380)):_inr[_xl:int(np.where(_m.any(0))[0].max())+15]=True
_nd=cv2.dilate((rig.NF|rig.NH).astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool)
_sm=np.where(_inr[None,:],((rig.yy<=YB[None,:])&(rig.fg|(rig.yy>YB[None,:]-60)))|(_nd&rig.fg&~_farfree),rig.fg&~_farfree&((rig.yy<=rig.ybf[None,:]+2)|_nd))                 # 腹の線より下は、手前の脚だけ（奥の脚との間の、細い切れはしを皮に入れない）
_low=np.where(_inr[None,:],rig.yy>YB[None,:]+2,rig.yy>rig.ybf[None,:]+2);_op=cv2.morphologyEx(_sm.astype(np.uint8),cv2.MORPH_OPEN,EL0(9)).astype(bool);_sm=np.where(_low,_op,_sm)
_o13=cv2.morphologyEx(_sm.astype(np.uint8),cv2.MORPH_OPEN,EL0(15)).astype(bool)
for _xl in (XLF,380):_bd=(rig.yy>YB[None,:]-14)&(np.abs(rig.xx-_xl)<45)&~_nd;_sm=np.where(_bd,_o13,_sm)      # つなぎ目（手で置いた左のはし）の小さなこぶを取る
_cl=cv2.morphologyEx(_sm.astype(np.uint8),cv2.MORPH_CLOSE,EL0(31)).astype(bool)
for _xl in (XLF,380):_sm=_sm|(_cl&(np.abs(rig.xx-_xl)<60)&(rig.yy>YB[None,:]-40)&(rig.yy<YB[None,:]+50))          # つなぎ目の角ばった段を、丸くうめる
_n,_lab,_st,_=cv2.connectedComponentsWithStats(_sm.astype(np.uint8));_sm=_lab==(1+int(np.argmax(_st[1:,4])))   # いちばん大きい 1 かたまりだけ
_fd=cv2.dilate((rig.FF|rig.FH).astype(np.uint8),EL0(19))>0;SHEET_RGB=np.where(_fd[...,None],rig.bodyRGB,rig.MF).astype(np.float32);   # 奥の脚に近い所は、奥の脚の色を消した胴の色で
SHEET_AL=cv2.GaussianBlur(_sm.astype(np.float32),(0,0),.8)
_add=_sm&_inr[None,:]&(~rig.fg|_fd)&(rig.yy>YB[None,:]-70)        # 新しく胴にした所・奥の脚の色が残る所は、まわりの胴の色で塗る
SHEET_RGB=cv2.inpaint(np.clip(SHEET_RGB,0,255).astype(np.uint8),(_add&~cv2.erode(_sm.astype(np.uint8),EL0(3)).astype(bool)|(_add&~rig.fg)).astype(np.uint8),5,cv2.INPAINT_TELEA).astype(np.float32)
far_from_near('leg_front_far','leg_front_near',rig.NF,rig.FF);far_from_near('leg_hind_far','leg_hind_near',rig.NH,rig.FH)
_body=cv2.erode((SHEET_AL>.5).astype(np.uint8),EL0(13))>0                               # 立ち姿で胴のかげになる所
for _n,_fm in (('leg_front_far',rig.FF),('leg_hind_far',rig.FH)):                          # 奥の脚の写しは、「胴のかげ」か「完成図で奥の脚が見えていた所の近く」だけ残す（胸の前へはみ出さない）
    _a=LIMB[_n]['al']>.5;_fy=FOOT[_n][1];_ry=np.arange(_fy-190,_fy-125);_le=np.array([np.where(_a[y])[0].min() for y in _ry],float);_re=np.array([np.where(_a[y])[0].max() for y in _ry],float)
    _kl,_bl=np.polyfit(_ry,_le,1);_kr,_br=np.polyfit(_ry,_re,1);_xm=int(np.where(_fm.any(0))[0].max())+4;_ok=(rig.xx>=_kl*rig.yy+_bl-3)&((rig.xx<=_xm)|(rig.yy>_fy-125)|(_n=='leg_hind_far'))   # 後ろは、ももが腹のかげに入るので前のふちを切らない;print('奥の脚のふちの線',_n,round(_kl,2),round(_kr,2))   # すねの前後のふちを、そのまままっすぐ上へ（肩のかたまり・ひじの出っぱりを見せない）
    _m=(LIMB[_n]['al']>.5)&_ok;_mo=cv2.morphologyEx(_m.astype(np.uint8),cv2.MORPH_OPEN,EL0(29)).astype(bool)        # 細い出っぱり・とがった角を落として、丸い輪かくにする（足先はそのまま）
    _m=np.where(rig.yy<FOOT[_n][1]-75,_mo,_m);LIMB[_n]['al']=cv2.GaussianBlur(_m.astype(np.float32),(0,0),1.0)
# ---- 6 版：胴の層（脚の下まで続く）と、ゆれの重み
YBB=YB.copy();YBB[1100:XLF+1]=np.linspace(rig.ybf[1100],YLF,XLF+1-1100);YBB=np.where((_xa>1080)&(_xa<XLF+3),YBB,YB)          # 手前の前脚のかげの、胴の下の線（読んだ線に小さなへこみがあった）
from scipy.ndimage import gaussian_filter1d
YBB=gaussian_filter1d(YBB,5)
_cn=np.where((rig.NF|rig.NH|rig.FF|rig.FH).any(0))[0];_legc=np.zeros(MW,bool);_legc[_cn]=True;_legc=cv2.dilate(_legc.astype(np.uint8)[None],np.ones((1,41),np.uint8))[0]>0
_fy=FOOT['leg_front_near'][1];_ry=np.arange(_fy-120,_fy-70);_kl,_bl=np.polyfit(_ry,[np.where(rig.NF[y])[0].min() for y in _ry],1);_kl=float(np.clip(_kl,-.6,.6));_bl=float(np.where(rig.NF[_fy-120])[0].min()-_kl*(_fy-120));print('わきの線',round(_kl,2),round(_bl))
WAKI=sm(_kl*rig.yy+_bl-24,_kl*rig.yy+_bl-4,rig.xx.astype(np.float32));WAKI=np.where(rig.yy>_fy-120,1,WAKI).astype(np.float32)      # 手前の前脚：すねの後ろのふちの線より後ろ（わきのかたまり）は、脚に入れない
_l0=cv2.cvtColor(np.clip(rig.MF,0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32);_med=np.median(_l0[rig.NF&(rig.yy>_fy-120)])
NFT=rig.NF&(WAKI>.5)&((_l0>=_med-5)|(rig.yy>_fy-120));NFT=cv2.morphologyEx(NFT.astype(np.uint8),cv2.MORPH_OPEN,EL0(9)).astype(bool)   # 前脚は、すねと同じ明るさの所だけ（わき・胸のかげは胴に残す。完成図では、奥の脚に接するまっすぐな切り口もここに入っていた）
_free=rig.fg&~rig.NF&~rig.NH&~_farfree&(rig.yy>YBB[None,:])&_legc[None,:]          # 脚の形から外した暗い所のうち、腹の線より下の分は、どこにも入れない（脚が離れると、とげになって残った）                    # 脚のある列で、腹の線より下にある「脚でない物」＝しっぽの先など。細い切れはしは捨てる
_free=cv2.morphologyEx(_free.astype(np.uint8),cv2.MORPH_OPEN,EL0(11)).astype(bool)
_nL,_lbL=cv2.connectedComponents(_free.astype(np.uint8));_adj=cv2.dilate((rig.NF|rig.NH|_farfree).astype(np.uint8),EL0(13))>0
for _i in range(1,_nL):
    if (_adj&(_lbL==_i)).sum()>0.15*(_lbL==_i).sum():_free[_lbL==_i]=False          # 脚にくっついている切れはしは、胴に入れない（脚が離れると、腹の下にこぶとして残った）
_bm=np.where(_legc[None,:],((rig.yy<=YBB[None,:])&(rig.fg|(rig.yy>YBB[None,:]-60)))|_free,rig.fg)                                    # 脚のある列は、胴の下の線まで。ほかは絵のまま
_n,_lab,_st,_=cv2.connectedComponentsWithStats(_bm.astype(np.uint8));_bm=_lab==(1+int(np.argmax(_st[1:,4])))
_add6=_bm&((~rig.fg)|(_fd&_inr[None,:]))&(rig.yy>YBB[None,:]-70)
BODY_RGB=cv2.inpaint(np.clip(rig.bodyRGB,0,255).astype(np.uint8),_add6.astype(np.uint8),5,cv2.INPAINT_TELEA).astype(np.float32);BODY_AL=cv2.GaussianBlur(_bm.astype(np.float32),(0,0),.8)
# ---- 手前の脚の層と、脚のかげの胴（6 版の 2 回め：1 つずつ作り直した）
_dp0=np.maximum(YBB[None,:]-rig.yy,0);_mx=(sm(120,160,_dp0)*(cv2.dilate((rig.NF|rig.NH).astype(np.uint8),EL0(27))>0))[...,None];BODY_RGB=(BODY_RGB*(1-_mx)+rig.MF*_mx).astype(np.float32)
_lum=cv2.cvtColor(np.clip(rig.MF,0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32)
LEGM={}
BODY_RGB=np.where((rig.NF&~NFT)[...,None],rig.MF,BODY_RGB).astype(np.float32)          # わきのかたまりは、絵のまま胴に
for _n,_m,_side in (('leg_front_near',NFT,-1),('leg_hind_near',rig.NH,+1)):
    # (1) 脚の形＝色で切り出した形そのまま。上に四角い「つなぎ」を足さない（しっぽ・わきの絵を巻きこんで、一緒に動いていた）
    _mm=_m.copy()
    # (2) 脚と腹の間の、暗いかげの帯は、脚の側に入れる（胴に残すと、脚が動いたあとに、かげだけが取り残された）
    _cx=np.where(_m.any(1),np.where(_m,rig.xx,-1 if _side>0 else 10**6).max(1) if _side>0 else np.where(_m,rig.xx,10**6).min(1),np.nan)
    _bel=(rig.xx>_cx[:,None]) if _side>0 else (rig.xx<_cx[:,None])
    _cr=rig.fg&~_m&(_lum<np.median(_lum[_m])-5)&(cv2.dilate(_m.astype(np.uint8),EL0(71))>0)&_bel&(rig.yy<=YBB[None,:])&~_farfree          # かげの帯を脚に入れるのは後ろ脚だけ（前脚のわきのかげは広く、脚と一緒に動かすと板のように見えた）
    _nn,_lb=cv2.connectedComponents((_cr|_m).astype(np.uint8));_keepl=np.unique(_lb[_m]);_cr=_cr&np.isin(_lb,_keepl);_cr=cv2.morphologyEx(_cr.astype(np.uint8),cv2.MORPH_OPEN,EL0(5)).astype(bool)
    _dm=cv2.distanceTransform((~_m).astype(np.uint8),cv2.DIST_L2,5);_crA=_cr*(1-(sm(16,58,_dm) if _side>0 else sm(8,36,_dm)))          # かげの帯は、脚から離れるほど薄く（四角い切り口を作らない）。同じ割合で、胴の側から消す
    LEGM[_n]=_mm
    _ra=LIMB[_n]['al']*(WAKI if _side<0 else 1);_ra=_ra*(cv2.GaussianBlur((cv2.dilate(_m.astype(np.uint8),EL0(5))>0).astype(np.float32),(0,0),2) if _side<0 else 1)*1.0;_zt=int(np.where(_m.any(1))[0].min())
    if _side<0:_ra=np.maximum(_ra*0,LIMB[_n]['al']*WAKI*(rig.yy<_zt+40)*cv2.GaussianBlur((_l0>=_med-5).astype(np.float32),(0,0),2))          # 前脚の「上へのつなぎ」は、脚のいちばん上より上だけ
    _hide=(_lum>=np.median(_lum[_m])-5)|_m          # 上へのつなぎ（rig の四角）は残すが、地の色でない物（しっぽ・わきのかげ）は入れない
    LIMB[_n]['rgb']=rig.MF;LIMB[_n]['al']=np.maximum(_ra*cv2.GaussianBlur(_hide.astype(np.float32),(0,0),2.0),np.maximum(cv2.GaussianBlur(_mm.astype(np.float32),(0,0),1.2),cv2.GaussianBlur(_crA.astype(np.float32),(0,0),1.0))).astype(np.float32)
    # (3) 脚のかげの胴：腹の線からの深さが同じ所の色を、腹の側のとなりの列から持ってくる。腹の側から離れるほど、上の方（地の色）を取るので、桃色の帯は細くなって消える
    _H=_m&_bm;_c=np.where(_H.any(0))[0];_xs=int(max(_c.max(),np.where(rig.FH.any(0))[0].max())+12) if _side>0 else int(_c.min()-30)
    _dep=np.maximum(YBB[None,:]-rig.yy,0);_t=np.abs(rig.xx-_xs).astype(np.float32);_sy=np.clip(YBB[_xs]-(_dep+150*sm(40,230,_t)),YBB[_xs]-260,MH-1).astype(np.int32)
    _src=cv2.GaussianBlur(BODY_RGB,(0,0),1.5)[_sy,_xs];_k=np.maximum(sm(0,6,cv2.distanceTransform(_H.astype(np.uint8),cv2.DIST_L2,5)),cv2.GaussianBlur((cv2.dilate(_cr.astype(np.uint8),EL0(9))>0).astype(np.float32),(0,0),2.0))*(1-sm(140,185,_dep))*_bm;_k=_k[...,None]          # 胴の側からは、かげの帯を丸ごと消す（細い線が残った）
    BODY_RGB=(BODY_RGB*(1-_k)+_src*_k).astype(np.float32);print('かげの帯',_n,int(_cr.sum()),'画素／基準の列',_xs)
# ---- しっぽ：別の層にして、胴の後ろで振る（これまでは胴の絵の一部をゆがめていただけで、胴に貼りついて見えた）
_g=cv2.cvtColor(np.clip(rig.MF,0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32);_gb=np.median(_g[rig.fg&(rig.xx>200)&(rig.xx<400)&(rig.yy>330)&(rig.yy<450)])
_tm=rig.fg&(_g<_gb-9)&(rig.xx<200)&(rig.yy>250)&(rig.yy<570);_tm=cv2.morphologyEx(_tm.astype(np.uint8),cv2.MORPH_OPEN,EL0(5));_nt,_lt,_stt,_=cv2.connectedComponentsWithStats(_tm);TAILM=_lt==(1+int(np.argmax(_stt[1:,4])))
_ty,_tx=np.where(TAILM);TTOP=int(_ty.min());TTIP=int(_ty.max());TROOT=(float(_tx[_ty<TTOP+12].mean())+10,float(TTOP+18));print('しっぽ',int(TAILM.sum()),'画素 上',TTOP,'先',TTIP,'付け根',TROOT)
_tcol=np.median(rig.MF[TAILM],axis=0);_td=cv2.dilate(TAILM.astype(np.uint8),EL0(37))>0
TAIL_RGB=np.where(TAILM[...,None],rig.MF,_tcol[None,None]).astype(np.float32);_tsm=cv2.GaussianBlur(TAILM.astype(np.float32),(0,0),3)>.5;TAIL_AL=cv2.GaussianBlur((_tsm|(_td&rig.fg&~TAILM&(rig.yy<TTIP-70))).astype(np.float32),(0,0),1.0)          # 太らせるのは上の方だけ（先まで太らせたら、先が二またに見えた）      # 胴のかげに入る側へ、しっぽの色で太らせておく
_bm2=(BODY_AL>.5)&~TAILM;_bm2=cv2.morphologyEx(_bm2.astype(np.uint8),cv2.MORPH_OPEN,EL0(7)).astype(bool);_loc=(rig.xx<240)&(rig.yy>TTOP-20)&(rig.yy<TTIP+50);_bm2=np.where(_loc,cv2.GaussianBlur(_bm2.astype(np.float32),(0,0),5)>.5,_bm2)          # しっぽを外した跡のふちを、なめらかに
BODY_AL=np.minimum(BODY_AL,cv2.GaussianBlur(_bm2.astype(np.float32),(0,0),.8))
TW=sm(TTOP+10,TTIP,rig.yy.astype(np.float32))**1.3                  # 付け根は動かず、先ほど大きく
YURE=0.22                                           # 胴が、脚につられて動く割合（脚＝1）。作り手：「脂肪のゆれは少しでいい」
RW=135.0                                            # 重みが 1 → 0 に落ちる幅（脚の形からの距離）
_lowf=sm(rig.ybf[None,:]+10,rig.ybf[None,:]+70,rig.yy.astype(np.float32))        # 腹の線より下（＝脚しか無い所）では、脚のまわりを丸ごと脚と一緒に動かす。足首の回りで網が折れない
def _wf(m):
    d=cv2.distanceTransform((~m).astype(np.uint8),cv2.DIST_L2,5);return (YURE*cv2.GaussianBlur(np.clip(1-d/RW,0,1).astype(np.float32),(0,0),10)).astype(np.float32)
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
SS=3;DS=2
def okiku(r0,a0,p,w,x0,y0):
    """皮（r0・a0）の点を、行き先 p へ置く。重なったら w の大きい方が上。返すのは同じ大きさの絵とすけ具合"""
    H,W=w.shape
    up=lambda a:cv2.resize(a,(W*SS,H*SS),interpolation=cv2.INTER_LINEAR)
    pu=up(p);wu=up(w);cu=up(r0);au=up(a0)
    fg=au>.5;dx=np.floor((pu[...,0][fg]-x0+.5)*DS).astype(np.int64);dy=np.floor((pu[...,1][fg]-y0+.5)*DS).astype(np.int64);WD,HD=W*DS,H*DS
    ok=(dx>=0)&(dx<WD)&(dy>=0)&(dy<HD);wv=wu[fg][ok];o=np.argsort(wv,kind='stable');idx=(dy[ok]*WD+dx[ok])[o]
    col=np.zeros((HD*WD,3),np.float32);cov=np.zeros(HD*WD,np.float32);wt=np.zeros(HD*WD,np.float32)
    col[idx]=cu[fg][ok][o];cov[idx]=1;wt[idx]=wv[o];col=col.reshape(HD,WD,3);cov=cov.reshape(HD,WD);wt=wt.reshape(HD,WD)
    cc=cv2.morphologyEx(cov,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8));den=cv2.blur(cov,(3,3));num=cv2.blur(col*cov[...,None],(3,3));hole=(cc>0)&(cov==0)
    col[hole]=(num/np.maximum(den,1e-6)[...,None])[hole];cov=cc
    A=cv2.resize(cov,(W,H),interpolation=cv2.INTER_AREA);Cc=cv2.resize(col*cov[...,None],(W,H),interpolation=cv2.INTER_AREA)/np.maximum(A,1e-6)[...,None]
    wtop=cv2.resize(wt,(W,H),interpolation=cv2.INTER_AREA);still=(wtop<.004)&(w<.004)                  # 動いていない所は、もとの絵をそのまま使う（ぼけさせない）
    Cc=np.where((A>.01)[...,None],Cc,r0);Cc=np.where(still[...,None],r0,Cc);A=np.where(still,a0,A)
    return Cc,A
def sheet_warp(rgb,al,n,stt):
    """5 版：網を逆向きに引き直さない。皮の点を 1 つずつ「行き先」へ置く。重なったら、脚に近い方（重みが大きい方）が上。
    細かく（もとの 3 倍の細かさで）置いて、2 倍の大きさの紙に描いてから縮めるので、ふちはなめらか"""
    L=LIMB[n];F=FOOT[n];m=_near_raw[n];ys,xs=np.where(m);x0,y0,x1,y1=int(max(0,xs.min()-260)),int(max(0,ys.min()-260)),int(min(MW,xs.max()+260)),MH
    gx,gy=np.meshgrid(np.arange(x0,x1,dtype=np.float64),np.arange(y0,y1,dtype=np.float64));src=np.stack([gx,gy],-1);w=WF[n][y0:y1,x0:x1]
    p=chain_w(L,F,src,w,stt['a'],stt['kn'],stt['st'],stt['ank']).astype(np.float32)
    r0=rgb[y0:y1,x0:x1];a0=al[y0:y1,x0:x1];Cc,A=okiku(r0,a0,p,w,x0,y0)
    FOLD.append(0);rgb=rgb.copy();al=al.copy();rgb[y0:y1,x0:x1]=Cc;al[y0:y1,x0:x1]=A;return rgb,al
# ---- 自動の点検：1 コマの影絵（A）から、不具合の量を数える。立ち姿の値との差を見る
EL=lambda k:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k))
def tenken(A,C=None):
    S=(A[...,0]>.5).astype(np.uint8);n,lab,stt,_=cv2.connectedComponentsWithStats(S);kata=int(sum(1 for i in range(1,n) if stt[i,4]>30))
    toge=int((S&(1-cv2.morphologyEx(S,cv2.MORPH_OPEN,EL(15))))[380:740].sum())          # 突起：細く飛び出た所（付け根の高さだけ。しっぽ・耳・足の指は見ない）
    hibi=int((cv2.morphologyEx(S,cv2.MORPH_CLOSE,EL(7))&(1-S))[380:740].sum())          # ひび・欠け：細い切れこみ
    inner=cv2.erode(S,EL(9));suji=int(((A[...,0]<.9)&(inner>0)).sum())                   # 半透明の筋：体の中なのに、すけている所
    d=dict(かたまり=kata,突起=toge,ひび=hibi,すけ=suji)
    if C is not None:                                                                     # 体の中の線の量：裂け目・ぎざぎざが出ると、もとの絵に無い線が増える
        g=cv2.cvtColor(np.clip(C,0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY);e=cv2.Canny(g,30,60);d['中の線']=int(((e>0)&(cv2.erode(S,EL(13))>0))[380:820].sum())
    return d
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
    srgb,sal=BODY_RGB,BODY_AL
    for n in ['leg_hind_near','leg_front_near']:srgb,sal=sheet_warp(srgb,sal,n,st[n])
    put((0,0,MW,MH),srgb,sal[...,None])
    for n in ['leg_hind_near','leg_front_near']:s=st[n];put(*warp(LIMB[n],FOOT[n],s['a'],s['kn'],s['st'],s['ank']))
    POSE.append((C,A));ST.append(st)
def rest_pose():
    C=np.zeros((MH,MW,3),np.float32);A=np.zeros((MH,MW,1),np.float32)
    def put(b,rgb,al):
        X0,Y0,X1,Y1=b;C[Y0:Y1,X0:X1]=C[Y0:Y1,X0:X1]*(1-al)+rgb*al;A[Y0:Y1,X0:X1]=np.maximum(A[Y0:Y1,X0:X1],al)
    for n in ['leg_hind_far','leg_front_far']:put(*warp(LIMB[n],FOOT[n],0,0,1,0))
    put((0,0,MW,MH),BODY_RGB,BODY_AL[...,None])
    for n in ['leg_hind_near','leg_front_near']:put(*warp(LIMB[n],FOOT[n],0,0,1,0))
    return C,A
import pickle;pickle.dump([(C.astype(np.uint8),A.astype(np.float16)) for C,A in POSE],open('/tmp/pose5.pkl','wb'))
_r=rest_pose();T0=tenken(_r[1],_r[0]);TT=[tenken(A,C) for C,A in POSE]
print('自動の点検（立ち姿 → 歩きの 54 コマの最大。突起・ひび・すけは画素数）：'+'／'.join(f"{k} {T0[k]}→{max(t[k] for t in TT)}（コマ {int(np.argmax([t[k] for t in TT]))}）" for k in T0),'／折り重なり',max(FOLD) if FOLD else 0)
_d=np.abs((rest_pose()[0]*rest_pose()[1]+np.float32([176,217,234])*(1-rest_pose()[1]))-np.where(rig.fg[...,None],rig.M,np.float32([176,217,234]))).mean(-1);print('立ち姿と完成図の差：5 より大きく違う画素',round(float((_d>5).mean()*100),2),'%')
print('伸び縮みの限界に当たった回数',sum(CLIP),'/',len(CLIP));print('54 コマの脚を作る時間',round(time.time()-t0),'秒')
# 足の位置の確かめ（体から見た足先 → 世界）
def foot_world(n,i):
    s=ST[i][n];L=LIMB[n];F=np.array(FOOT[n],float);p=chain(L,FOOT[n],F[None],s['a'],s['kn'],s['st'],s['ank'])[0];bob=float(UP(us[i]))/100*709;Mt=cv2.getRotationMatrix2D((887,815),float(TL(us[i])),1.0);q=Mt[:,:2]@p+Mt[:,2]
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
TDIR=1.0
def second(C,A,i,f):
    u=us[i];t=f/30;C=C.copy();mx,my=xx.copy(),yy.copy()
    if any(abs(t-b)<.075 for b in (1.25,3.9,4.2)):            # まばたき（目を、まわりの肌の色でおおい、細い線）
        col=tuple(float(c) for c in C[262,1440]);cv2.ellipse(C,(1456,246),(13,12),0,0,360,col,-1,cv2.LINE_AA);cv2.ellipse(C,(1456,246),(10,5),0,20,160,(40,25,30),2,cv2.LINE_AA)
    hd=np.radians(float(NK(u-.06))*2.5)                       # 首：JSON の ±1.5 度を 2.5 倍・少し遅らせる
    mx,my=invrot(mx,my,(1215,330),-hd*WH)
    tl=np.radians(7+8*np.sin(2*np.pi*(u+.1))+3*np.sin(2*np.pi*t/3.6))                       # しっぽ：胴から離れる向きに 0〜18 度。歩みに合わせて振る
    tmx,tmy=invrot(xx.astype(np.float64),yy.astype(np.float64),TROOT,TDIR*tl*TW);tc=cv2.remap(TAIL_RGB,tmx.astype(np.float32),tmy.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);ta=cv2.remap(TAIL_AL,tmx.astype(np.float32),tmy.astype(np.float32),cv2.INTER_LINEAR,borderValue=0)[...,None]
    A0=(A if A.ndim==3 else A[...,None]).astype(np.float32);AN=A0+ta*(1-A0);C=((C*A0+tc*ta*(1-A0))/np.maximum(AN,1e-4)).astype(np.float32);A=AN   # 胴の後ろに置く
    fl=lambda t0:(np.sin((t-t0)/.22*np.pi*2)*np.exp(-(t-t0)*5) if 0<t-t0<.6 else 0)
    e=np.radians(18)*(fl(.7)+fl(2.9)+fl(4.6));mx,my=invrot(mx,my,(1352,196),e*WEN);mx,my=invrot(mx,my,(1402,168),e*.6*WEF)      # 耳
    my=my-3.2*np.cos(2*np.pi*2*(u-.375-.12/1.8))*GB                                                   # 腹のゆれ（歩みの 2 倍の速さ・0.12 秒遅れ）
    sf=ST[i]['leg_front_near'];sh=ST[i]['leg_hind_near']
    my=my+5*(np.sin(np.pi*sf['r']) if sf['on'] else -.5*sf['lift'])*GS+5*(np.sin(np.pi*sh['r']) if sh['on'] else -.5*sh['lift'])*GH      # 体重が乗った側の肩・腰が盛り上がる
    mx=mx.astype(np.float32);my=my.astype(np.float32);return cv2.remap(C,mx,my,cv2.INTER_LINEAR,borderValue=0),cv2.remap(A,mx,my,cv2.INTER_LINEAR,borderValue=0)[...,None]
# ---- 書き出し
sc=.42;W,H=1280,720;GY=560;CY=3
ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','out/aruki_6版.mp4'],stdin=subprocess.PIPE)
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
ff.stdin.close();ff.wait();cv2.imwrite('out/aruki_6版_8コマ.png',np.vstack([np.hstack(sheet[:4]),np.hstack(sheet[4:])]))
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
def crop2(i,x0,x1,y0,y1,k=2):
    C,A=POSE[i];im=np.clip(C*A+np.float32([176,217,234])*(1-A),0,255).astype(np.uint8);return cv2.resize(im[y0:y1,x0:x1],None,fx=k,fy=k,interpolation=cv2.INTER_NEAREST)
cv2.imwrite('/tmp/z5.png',np.vstack([np.hstack([crop2(i,1060,1300,470,640) for i in (27,33,40)]),np.hstack([crop2(i,150,390,640,810) for i in (27,33,40)])]))
