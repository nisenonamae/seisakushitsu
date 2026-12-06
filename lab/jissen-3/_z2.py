import pickle,numpy as np,cv2,sys
POSE=pickle.load(open('/tmp/pose5.pkl','rb'))
x0,x1,y0,y1=[int(a) for a in sys.argv[1:5]];fr=[int(a) for a in sys.argv[5:]]
def crop(i):
    C,A=POSE[i];im=np.clip(C*A+np.float32([176,217,234])*(1-A),0,255).astype(np.uint8);im=np.ascontiguousarray(im[y0:y1,x0:x1]);cv2.putText(im,str(i),(8,30),0,1,(0,0,0),2);return im
cv2.imwrite('/tmp/zz.png',np.hstack([crop(i) for i in fr]))
