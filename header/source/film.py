"""Noise -> portrait -> explosions -> particles -> name -> noise. 24 fps, 20 s, loops exactly."""
import numpy as np,cv2,sys,os
from multiprocessing import Pool
from PIL import Image,ImageDraw,ImageFont
W,H,FPS,T=1280,512,24,21.5;NF=int(T*FPS);cv2.setNumThreads(1);BG=np.array([13,17,23],np.float32)/255
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1));sm=lambda s:(lambda u:u*u*u*(u*(u*6-15)+10))(np.clip(s,0,1))
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
# ---------------------------------------------------------------- the scene
# sim, start s, x centre, ground y, width px, flip, playback rate, haze (distance)
EV=[(2,5.45,980,352,430,0,.85,.42),(1,5.75,318,366,430,1,1.0,.16),(2,6.1,330,350,360,1,.8,.42),(0,6.35,958,366,470,0,1.0,.14),(1,7.0,1130,362,330,0,1.0,.20),(0,7.35,118,372,390,1,1.0,.12),(2,6.8,520,384,500,0,.95,.05),(2,7.3,880,386,480,1,.95,.05),(1,8.25,470,376,330,0,1.1,.08),(0,8.6,830,376,340,1,1.1,.08),(1,9.0,1190,380,340,1,1.1,.05),(2,8.9,250,390,520,1,1.0,.03)]
def fractal(n,b,seed,w=W,h=H):
    r=np.random.default_rng(seed);f=np.fft.rfft2(r.normal(size=(h,w)));q=np.hypot(np.fft.fftfreq(h)[:,None]*h,np.fft.rfftfreq(w)[None]*w*h/w);a=np.fft.irfft2(f*np.maximum(q,1)**-b*(q>n),s=(h,w));return (a/a.std()).astype(np.float32)
def assets():
    p=cv2.imread('person.png',-1).astype(np.float32)/255;P,A=p[...,2::-1],p[...,3:]
    r,c=(cv2.imread(n)[...,::-1].astype(np.float32)/255 for n in('plate_raw.png','coarse.png'));m=(ss(430,520,xx)*(1-ss(780,870,xx)))[...,None]
    n=[fractal(3,1.55,s) for s in(1,2,3)];np.savez('as.npz',P=P,A=A,B=r*(1-m)+c*m,n=np.stack(n))
_=None
def load():
    global _
    if _ is None:
        z=np.load('as.npz');_={k:z[k] for k in z};_['fx']=[np.load(f'fx{i}.npy',mmap_mode='r') for i in range(3)]
    return _
def rs(a,dx,dy):return cv2.remap(a,xx+dx.astype(np.float32),yy+dy.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def scene(t):
    z=load();B=z['B'].copy();n=z['n'];E=np.zeros((H,W),np.float32);smoke=0;fxA=np.zeros((H,W,3),np.float32);tr=np.ones((H,W,1),np.float32);floor=np.zeros((H,W),np.float32);ring=0;rx=0;ry=0
    for i,(s,t0,cx,gy,w,fl,rate,hz) in enumerate(EV):
        a=t-t0
        if a<=0:continue
        F=z['fx'][s];f=min(a*FPS*rate,len(F)-1.001);j=int(f);o=F[j].astype(np.float32)*(1-f+j)+F[j+1].astype(np.float32)*(f-j)
        if fl:o=o[:,::-1]
        h=int(w*o.shape[0]/o.shape[1]);o=cv2.resize(o,(w,h),interpolation=cv2.INTER_LINEAR)
        base=np.clip((h-1-np.arange(h))/(h*.075),0,1)[:,None,None]**.8;side=ss(0,w*.24,np.minimum(np.arange(w),w-1-np.arange(w)))[None,:,None];o=o*base*side
        x0,y0=int(cx-w/2),int(gy-h*.965);sx,sy=max(0,-x0),max(0,-y0);ex,ey=min(w,W-x0),min(h,H-y0);o=o[sy:ey,sx:ex];q=(slice(y0+sy,y0+ey),slice(x0+sx,x0+ex))
        c=o[...,:3]*(1-hz*.4)+np.array([.36,.34,.35])*o[...,3:4]*hz*.55;al=np.clip(o[...,3:4],0,1)
        fxA[q]=fxA[q]*(1-al)+c;tr[q]=tr[q]*(1-al);E[q]+=np.minimum(o[...,4],2)
        k=np.exp(-a*1.1)*ss(0,.12,a);floor+=np.exp(-((xx-cx)/(w*.62))**2-((yy-gy-16)/46)**2)*(yy>gy-14)*(.18+k*1.0)*(1-hz)
        # shockwave: a thin lens racing out over the valley floor
        R=a*430*(w/430);d=np.sqrt(((xx-cx))**2+((yy-gy)*2.7)**2)+1e-3;g=np.exp(-((d-R)/(13+a*16))**2)*np.exp(-a*2.7)*(1-hz);rx=rx-g*(xx-cx)/d*7;ry=ry-g*(yy-gy)*2.7/d*3.2;ring=ring+g
    lum=cv2.GaussianBlur(cv2.resize(E,(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),9);lum=cv2.resize(lum,(W,H));I=float(np.clip(E.mean()*13,0,1.25))
    calm=1-ss(5.4,7.6,t)
    B=B*(1-.10*calm)*np.array([1-.05*calm,1,1+.05*calm]);B=B*(1+.12*np.clip(lum*3,0,1.6)[...,None]*np.array([1.2,.7,.4]))+np.minimum(floor,1.3)[...,None]*np.array([.40,.185,.06])*(.25+B)
    if not np.isscalar(rx):                                                     # heat shimmer sits just above flame
        hot=cv2.GaussianBlur(np.roll(np.minimum(E,1.2),-14,0),(0,0),11);u=int(t*92)%H;v=int(t*61)%H;hx=np.roll(n[0],-u,0)-np.roll(n[1],-v,0);full=B*tr+fxA
        g0=cv2.resize(n[0][::4,::4],(W,H));hx=cv2.GaussianBlur(np.roll(n[2],-u,0)*1.0,(0,0),1.6);B=rs(full.astype(np.float32),rx+hx*hot*4.2,ry+np.roll(hx,40,1)*hot*3.0)
        B=B*(1+.10*np.minimum(ring,1))[...,None] if not np.isscalar(ring) else B
    bloom=cv2.GaussianBlur(cv2.resize(np.maximum(B-.80,0).astype(np.float32),(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),7);B=B+cv2.resize(bloom,(W,H))*.75+np.clip(lum,0,1)[...,None]*np.array([.17,.066,.018])
    # ground dust, two depths, rolling outward and downwind
    act=ss(5.6,8.4,t)
    def dust(sp,yc,sg,amp,cw,ph):
        q=np.roll(n[0],int(-t*sp+ph),1)*.62+np.roll(n[1],int(-t*sp*1.7),1)*.5+np.roll(np.roll(n[2],int(-t*sp*2.3),1),int(t*9),0)*.32
        d=np.clip(q*.55+.42,0,1.6)*np.exp(-((yy-yc+q*7)/sg)**2)*amp;d=1-np.exp(-d);c=np.array(cw)*(.78+.16*q[...,None])+np.clip(lum*2.2,0,.55)[...,None]*np.array([.62,.27,.07]);return d[...,None],c
    d,c=dust(26,374,26,.22+1.05*act,(.53,.41,.31),0);B=B*(1-d)+c*d
    B=embers(B,t,False)
    # portrait: untouched pixels, only the light changes
    P,A=z['P'],z['A'];lw=float(np.clip(lum[230:380,60:560].mean()*5,0,1));rw=float(np.clip(lum[230:380,720:1220].mean()*5,0,1))
    fire=np.clip(P[...,0]-P[...,2]-.10,0,.5)[...,None];cool=P*np.array([.90,.965,1.05])-fire*np.array([.10,.03,-.02])
    near=cv2.GaussianBlur(A[...,0],(0,0),9);rim=np.clip(1-near,0,1)*A[...,0];sidel=ss(660,420,xx) if False else 1-ss(480,700,xx);sider=ss(620,820,xx);lt=(sidel*lw+sider*rw)
    face=np.exp(-(((xx-627)/80)**2+((yy-115)/95)**2)**2);k=ss(5.5,7.4,t);D=cool*(1-k)+P*k
    D=D*(1+(lt*.20*(1-.75*face))[...,None]*np.array([1.25,.62,.22]))+(rim*lt*(1-.6*face)*1.0)[...,None]*np.array([.62,.27,.075])*(.35+P)
    B=B*(1-A)+D*A
    # low dust in front, over the hem and the stones
    d,c=dust(44,506,44,.10+.62*act,(.56,.44,.33),300);B=B*(1-d*.8)+c*d*.8
    return embers(B,t,True)
rg=np.random.default_rng(3);NE=2300;eb=rg.integers(0,len(EV),NE);er=rg.random((NE,8)).astype(np.float32)
def embers(B,t,fr):
    e=np.array([v[1] for v in EV])[eb];cx=np.array([v[2] for v in EV])[eb];gy=np.array([v[3] for v in EV])[eb];L=1.5+2.4*er[:,0];st=e+er[:,1]**1.6*3.6;a=t-st;front=er[:,7]>.86;ok=(a>0)&(a<L)&(front==fr)
    if not ok.any():return B
    lay=np.zeros((H,W,3),np.float32)
    sc=np.where(front,1.9,.85);ang=(er[:,2]-.5)*2.5;v=(70+210*er[:,3])*sc
    def pos(a):
        dr=(1-np.exp(-1.5*a))/1.5;x=cx+(er[:,4]-.5)*150+np.sin(ang)*v*dr+22*a+7*np.sin(a*3.1+er[:,5]*40)*a;y=gy-10-np.cos(ang)*v*1.15*dr+np.where(front,16,9)*a*a*er[:,6]+5*np.cos(a*2.6+er[:,5]*70);return x,y
    for s in range(8):
        x,y=pos(a-s*.0055);k=ok&(x>1)&(x<W-3)&(y>1)&(y<H-3);tw=(.65+.35*np.sin(a*17+er[:,5]*60))*np.minimum(1,a*8)*np.clip((L-a)/L*1.7,0,1)*np.where(front,.95,.55)/8*2.2
        i,j=x[k].astype(int),y[k].astype(int);fx,fy=x[k]-i,y[k]-j;c=np.stack([np.ones(k.sum()),.62-.30*(a/L)[k],.24-.17*(a/L)[k]],1)*tw[k][:,None]
        for di,dj,w in((0,0,(1-fx)*(1-fy)),(1,0,fx*(1-fy)),(0,1,(1-fx)*fy),(1,1,fx*fy)):np.add.at(lay,(j+dj,i+di),(c*w[:,None]).astype(np.float32))
    lay*=(1-.85*np.exp(-(((xx-627)/85)**2+((yy-110)/105)**2)**2))[...,None]
    return B+lay*1.5+cv2.GaussianBlur(lay,(0,0),2.2)*1.5
def tone(B):                                                                     # soft shoulder, photo contrast kept below it
    B=np.maximum(B,0);k=.82;return np.where(B>k,k+(1-k)*(1-np.exp(-(B-k)/(1-k))),B)
if __name__=='__main__' and sys.argv[1]=='scene':
    if not os.path.exists('as.npz'):assets()
    ts=[float(a) for a in sys.argv[2:]]
    with Pool(4) as p:r=p.map(scene,ts,chunksize=1)
    r=[(tone(a)*255).astype(np.uint8)[...,::-1] for a in r];r+= [r[0]*0]*(len(r)%2);cv2.imwrite('sc.png',np.vstack([np.hstack(r[i:i+2]) for i in range(0,len(r),2)]))
