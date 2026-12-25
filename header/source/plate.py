import sys;sys.path.insert(0,'pk')
import numpy as np,cv2,onnxruntime as o
W,H=1280,512;im=cv2.imread('src.png').astype(np.float32)/255;H0,W0=im.shape[:2]
F,T,U=(np.load(f'm_{n}.npy').astype(np.float32) for n in('full','tile','hum'))
E=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1));ub=(U>.5).astype(np.uint8)
inn=cv2.erode(ub,E(7));inn[-9:]=ub[-9:];out=cv2.dilate(ub,E(9));a=np.maximum(F,T);tor=np.zeros((H0,W0),np.float32);tor[520:,740:820]=1
a=np.maximum(a,np.clip(U*1.6-.3,0,1)*tor);a=np.where(inn>0,1,a)*out;a=np.clip((a-.06)/.88,0,1)
# foreground colour, with the old background unmixed at the edges
def fg(I,a,r):
    b=lambda x:cv2.blur(x,(r,r));A=b(a)[...,None];Fh=b(I*a[...,None])/(A+1e-5);Bh=b(I*(1-a)[...,None])/(1-A+1e-5);return np.clip(Fh+a[...,None]*(I-a[...,None]*Fh-(1-a[...,None])*Bh),0,1)
C=fg(im,a,45);C=fg(im,a,7)*.6+C*.4;C=np.where(a[...,None]>.995,im,C)
al=cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA);Cs=cv2.resize(C*a[...,None],(W,H),interpolation=cv2.INTER_AREA)/(al[...,None]+1e-5)
cv2.imwrite('person.png',(np.dstack([np.clip(Cs,0,1),al])*255+.5).astype(np.uint8))
# ---- plate
I=cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA);k=W/W0;m=np.zeros((H,W),np.uint8)
P=lambda p:cv2.fillPoly(m,[(np.array(p)*k).astype(np.int32)],255)
P([(0,385),(120,370),(135,240),(260,205),(380,235),(430,190),(500,215),(560,290),(660,310),(720,380),(800,420),(800,612),(500,608),(300,590),(200,620),(0,640)])
P([(1060,300),(1130,285),(1215,330),(1240,290),(1340,265),(1430,212),(1545,212),(1590,300),(1680,280),(1765,290),(1780,380),(1800,600),(1600,612),(1150,612)])
sm=m.copy();pm=(cv2.dilate((al>.02).astype(np.uint8),E(7))*255)
med=cv2.medianBlur((I*255).astype(np.uint8),9).astype(np.float32)/255;sp=((I[...,2]-med[...,2]>.07)&(I[...,2]-I[...,0]>.22)).astype(np.uint8)*255;sp=cv2.dilate(sp,E(2))
L=I[...,2].copy();msk=np.maximum(np.maximum(m,pm),sp);msk[:int(60*k)]=np.maximum(pm,0)[:int(60*k)]
so=o.SessionOptions();so.intra_op_num_threads=6;S=o.InferenceSession('models/lama.onnx',so)
def lama(I,m):
    r=S.run(None,{'image':I[...,::-1].transpose(2,0,1)[None].astype(np.float32).copy(),'mask':(m[None,None]>0).astype(np.float32)})[0][0].transpose(1,2,0)[...,::-1]
    return np.clip(r/(255 if r.max()>2 else 1),0,1)
# coarse structure on a squeezed frame, then native detail from the outside in
co=cv2.resize(lama(cv2.resize(I,(512,512),interpolation=cv2.INTER_AREA),cv2.resize(msk,(512,512),interpolation=cv2.INTER_NEAREST)),(W,H),interpolation=cv2.INTER_CUBIC)
J=I.copy();rem=msk.copy()
for x in (0,768,200,568,384):
    q=slice(x,x+512);r=lama(J[:,q],rem[:,q]);mm=(rem[:,q]>0)[...,None].astype(np.float32);ed=np.minimum(np.arange(512),np.arange(512)[::-1])
    ok=np.ones(512,bool)
    if x>0:ok&=np.arange(512)>90
    if x<768:ok&=np.arange(512)<422
    mm=mm*ok[None,:,None];J[:,q]=J[:,q]*(1-mm)+r*mm;rem[:,q]=np.where(mm[...,0]>0,0,rem[:,q])
cv2.imwrite('plate_raw.png',(J*255+.5).astype(np.uint8));cv2.imwrite('coarse.png',(co*255).astype(np.uint8))
g=np.full((H,W,3),(.45,.6,.3),np.float32);cv2.imwrite('pl.png',np.vstack([(J*255).astype(np.uint8),(co*255).astype(np.uint8),((Cs*al[...,None]+g*(1-al[...,None]))*255).clip(0,255).astype(np.uint8)]))
