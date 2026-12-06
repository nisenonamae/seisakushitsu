"""lab/jissen-3：歩きの試し。ChatGPT の JSON の角度（8 つの時点）を、なめらかにつないで 1 周期 54 コマにし、3 周期歩かせる。"""
import json,subprocess,numpy as np,cv2,time,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from scipy.interpolate import CubicSpline
import rig
J=json.load(open('ugoki.json'))['walk'];ph=np.array(J['phases']+[1.0]);N=int(round(J['cycle_seconds']*30))
def per(v):return CubicSpline(ph,np.array(v+[v[0]],float),bc_type='periodic')
KEY={'leg_front_near':('shoulder','elbow'),'leg_hind_near':('hip','knee'),'leg_front_far':('shoulder','elbow'),'leg_hind_far':('hip','knee')}
S={n:(per(J[n][a]),per(J[n][b])) for n,(a,b) in KEY.items()};UP=per(J['body_up_down_percent_of_height']);TL=per(J['body_tilt'])
FOOT={'leg_front_near':(985,815),'leg_hind_near':(205,815),'leg_front_far':(1210,812),'leg_hind_far':(430,812)}
def footx(n,u):
    L=rig.LIMB[n];P=np.array(L['P'],float);K=np.array(L['K'],float);F=np.array(FOOT[n],float);a=-np.radians(float(S[n][0](u)));k=np.radians(float(S[n][1](u)))
    R=lambda v,t:np.array([v[0]*np.cos(t)-v[1]*np.sin(t),v[0]*np.sin(t)+v[1]*np.cos(t)])
    K1=P+R(K-P,a);F1=P+R(F-P,a);return (K1+R(F1-K1,k))[0]
us=np.arange(N)/N
# 進む速さ：足が地面についている間、足が後ろへ動く速さの平均（4 本の平均）に合わせる（足がすべらないように）
vs=[]
for n in KEY:
    on=np.interp(us,J['phases'],J[n]['foot_on_ground'])>.5;fx=np.array([footx(n,u) for u in us]);d=np.diff(np.r_[fx,fx[0]]);vs.append(-d[on].mean()*N)
V=float(np.mean(vs));print('1 周期に進む距離（完成図の画素）：足の動きから',[round(v) for v in vs],'→ 使う値',round(V),'／JSON の値',round(J['stride_length_per_body_length']*1618))
for n in KEY:
    on=np.interp(us,J['phases'],J[n]['foot_on_ground'])>.5;w=np.array([footx(n,u)+V*u for u in us]);print(' 足のすべり（地面についている間の、足の位置のぶれ）',n,round(float(w[on].max()-w[on].min())),'画素（完成図の大きさで）')
t0=time.time();P=[]
for i,u in enumerate(us):P.append(rig.pose({n:(float(S[n][0](u)),float(S[n][1](u))) for n in KEY}))
print('54 コマを作る時間',round(time.time()-t0),'秒')
sc=.42;W,H=1280,720;GY=560
ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','out/aruki_曲げる方式.mp4'],stdin=subprocess.PIPE)
rng=np.random.RandomState(3);peb=[(rng.randint(-200,1500),rng.randint(GY+6,GY+120),rng.randint(3,9)) for _ in range(60)]
sheet=[]
for f in range(N*3):
    u=(f%N)/N;C,A=P[f%N];x=120+V*sc*f/N;bob=-float(UP(u))/100*709*sc;tl=float(TL(u))
    bg=np.zeros((H,W,3),np.float32);bg[:GY]=(189,226,243);bg[GY:]=(98,173,227);bg[GY-40:GY]=(130,190,232)
    for px,py,pr in peb:cv2.ellipse(bg,(px,py),(pr*2,pr),0,0,360,(80,150,205),-1)
    Mt=cv2.getRotationMatrix2D((887,815),tl,sc);Mt[0,2]+=x+(887-79)*sc-887;Mt[1,2]+=GY+bob-815      # 足もとのまん中を軸に、傾き・大きさ・場所
    c=cv2.warpAffine(C,Mt,(W,H),flags=cv2.INTER_AREA);a=cv2.warpAffine(A,Mt,(W,H),flags=cv2.INTER_AREA)[...,None]
    cx=x+(887-79)*sc;sh=np.zeros((H,W),np.float32);cv2.ellipse(sh,(int(cx),GY+4),(int(760*sc),int(40*sc)),0,0,360,.33,-1);sh=cv2.GaussianBlur(sh,(0,0),7)[...,None]
    fr=bg*(1-sh)+np.float32([35,56,107])*sh;fr=fr*(1-a)+c*a;fr8=np.clip(fr,0,255).astype(np.uint8);ff.stdin.write(fr8.tobytes())
    if f in (0,7,14,20,27,34,41,47):sheet.append(cv2.resize(fr8[300:640,max(0,int(x)-20):int(x)+820],(420,170)))
ff.stdin.close();ff.wait();cv2.imwrite('out/aruki_8コマ.png',np.vstack([np.hstack(sheet[:4]),np.hstack(sheet[4:])]))
