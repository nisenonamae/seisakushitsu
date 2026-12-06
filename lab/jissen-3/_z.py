import pickle,numpy as np,cv2,sys
POSE=pickle.load(open('/tmp/pose5.pkl','rb'))
def crop(i,x0,x1,y0=400):
    C,A=POSE[i];im=np.clip(C*A+np.float32([176,217,234])*(1-A),0,255).astype(np.uint8);im=np.ascontiguousarray(im[y0:887,x0:x1]);cv2.putText(im,str(i),(8,30),0,1,(0,0,0),2);return im
fr=[int(a) for a in sys.argv[3:]] or [0,7,14,20,27,34,40,47]
x0,x1=int(sys.argv[1]),int(sys.argv[2])
cv2.imwrite('/tmp/zz.png',np.vstack([np.hstack([crop(i,x0,x1) for i in fr[:4]]),np.hstack([crop(i,x0,x1) for i in fr[4:8]])])[::2,::2] if len(fr)>4 else np.hstack([crop(i,x0,x1) for i in fr]))
