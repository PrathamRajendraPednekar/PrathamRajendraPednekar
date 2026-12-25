"""Cut the portrait out of the photo and rebuild the calm valley behind it."""
import sys;sys.path.insert(0,'pk')
import numpy as np,cv2,onnxruntime as o
so=o.SessionOptions();so.intra_op_num_threads=6
im=cv2.imread('src.png');H0,W0=im.shape[:2];f=im[...,::-1].astype(np.float32)/255
def net(m,x,n,mean,sd):
    s=net.c.setdefault(m,o.InferenceSession(f'models/{m}.onnx',so));h,w=x.shape[:2]
    y=((cv2.resize(x,(n,n),interpolation=cv2.INTER_AREA)-mean)/sd).astype(np.float32).transpose(2,0,1)[None]
    r=s.run(None,{s.get_inputs()[0].name:y})[0][0,0];r=(r-r.min())/(r.max()-r.min());return cv2.resize(r,(w,h),interpolation=cv2.INTER_CUBIC)
net.c={}
full=net('isnet',f,1024,.5,1.0);acc=np.zeros((H0,W0));ww=np.zeros((H0,W0))
for x in (0,300,595,890,1190):
    p=net('isnet',f[:,x:x+793],1024,.5,1.0);r=1-np.abs(np.linspace(-1,1,793))*.95;acc[:,x:x+793]+=p*r;ww[:,x:x+793]+=r
tile=acc/ww;hum=net('human',f,320,np.array([.485,.456,.406]),np.array([.229,.224,.225]))
np.save('m_full.npy',full);np.save('m_tile.npy',tile);np.save('m_hum.npy',hum)
def gf(I,p,r,e):
    b=lambda a:cv2.boxFilter(a,-1,(r,r));mI=b(I);mp=b(p);a=(b(I*p)-mI*mp)/(b(I*I)-mI*mI+e);bb=mp-a*mI;return b(a)*I+b(bb)
v=lambda a:cv2.cvtColor((np.clip(a,0,1)*255).astype(np.uint8),cv2.COLOR_GRAY2BGR)
cv2.imwrite('masks.png',cv2.resize(np.vstack([v(full),v(tile),v(hum)]),None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA))
