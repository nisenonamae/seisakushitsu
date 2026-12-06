import sys,os,numpy as np,cv2;sys.path.insert(0,'.')
src=open('aruku3.py').read().split("us=np.arange(N)/N;t0=time.time()")[0];exec(src)
u=0.0;st={n:leg_state(n,u) for n in KEY}
BG=np.float32([255,0,255])
def lay(names,body):
    C=np.zeros((MH,MW,3),np.float32)+BG;
    def put(box,rgb,al):
        X0,Y0,X1,Y1=box;C[Y0:Y1,X0:X1]=C[Y0:Y1,X0:X1]*(1-al)+rgb*al
    for n in ['leg_hind_far','leg_front_far']:
        if n in names:s=st[n];put(*warp(LIMB[n],FOOT[n],s['a'],s['kn'],s['st'],s['ank']))
    if body:put((0,0,MW,MH),rig.bodyRGB,rig.bodyAl[...,None])
    for n in ['leg_hind_near','leg_front_near']:
        if n in names:s=st[n];put(*warp(LIMB[n],FOOT[n],s['a'],s['kn'],s['st'],s['ank']))
    return C
allL=list(KEY)
rows=[]
for box in [(0,360,520,720),(840,360,1360,720)]:
    x0,y0,x1,y1=box;rows.append(np.hstack([lay(allL,True)[y0:y1,x0:x1],lay([],True)[y0:y1,x0:x1],lay(['leg_hind_near','leg_front_near'],False)[y0:y1,x0:x1],lay(['leg_hind_far','leg_front_far'],False)[y0:y1,x0:x1]]))
cv2.imwrite('/tmp/a3/layers.png',np.vstack(rows))
print({n:(round(float(np.degrees(st[n]['a'])),1),round(st[n]['st'],3)) for n in KEY})
