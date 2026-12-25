import numpy as np,cv2,sys,os,time
from film import *
import film
N=240000;S0,S1=2.9,12.4                                  # span for which scene frames are rendered
def curl(P,t):                                            # Concept B's flow field
    x,y=P[:,0]/160,P[:,1]/160
    u=np.cos(1.3*y+.8*np.sin(.9*x+t))+.55*np.cos(2.7*y-1.6*x+1.7*t)+.25*np.cos(5.1*y+3.3*x);v=.85*np.sin(1.25*x+.6*np.sin(1.1*y-t))+.33*np.cos(2.7*y-1.6*x+1.7*t)+.16*np.cos(5.1*y+3.3*x)
    return np.stack([u,v],1).astype(np.float32)
def order(P,b=90):
    n=len(P);o=np.argsort(P[:,0],kind='stable');c=np.empty(n,int);c[o]=np.arange(n)*b//n;return np.lexsort((P[:,1],c))
def maps():
    z=load();A=z['A'][...,0];n1=cv2.GaussianBlur(z['n'][2],(0,0),2);n1=n1/n1.std();n2=cv2.GaussianBlur(z['n'][0],(0,0),1);n2/=n2.std();r=np.hypot((xx-627)/560,(yy-120)/420)
    wn=np.random.default_rng(5).random((H,W)).astype(np.float32);wn=wn*.65+cv2.GaussianBlur(wn-.5,(0,0),1.1)*3.2+.17     # grain-sized threshold, so pictures break into grains, not patches
    face=np.exp(-(((xx-627)/92)**2+((yy-112)/112)**2)**2);wf=np.random.default_rng(6).random((H,W)).astype(np.float32)*.30;wn=wn*(1-face)+wf*face      # the face melts evenly, one pixel-sized grain at a time
    pers=3.10+1.10*np.clip(r,0,1.1)+.05*n1+.34*wn;back=4.02+.40*np.clip(np.abs(yy-250)/256,0,1)+.09*n2+.05*n1+.50*wn;arr=np.where(A>.5,pers,back)
    face=np.exp(-(((xx-627)/92)**2+((yy-112)/112)**2)**2)
    dp=10.25+.90*np.clip(1-np.abs(xx-640)/600,0,1)+.07*n1+.42*wn;dp=dp*(1-face)+(11.42+.12*np.clip((230-yy)/230,0,1)+.02*n1+.40*wn)*face
    big=np.minimum(np.hypot((xx-300)/330,(yy-320)/210),np.hypot((xx-970)/330,(yy-320)/210))                  # smoke and fire let go first, the far sky last
    db=9.55+.42*np.clip(big,0,1.6)+.07*n2.clip(-2,2)+.05*n1+.75*wn;return arr.astype(np.float32),np.where(A>.5,dp,db).astype(np.float32),A
def faceband():return np.exp(-(((xx-627)/92)**2+((yy-112)/112)**2)**2)
def setup():
    r=np.random.default_rng(8);arr,rel,A=maps();face=np.exp(-(((xx-627)/80)**2+((yy-112)/100)**2)**2);p=(1+.9*A+2.2*face).ravel();k=r.choice(W*H,N,replace=False,p=p/p.sum())
    S=np.stack([k%W+r.random(N)*.8-.4,k//W+r.random(N)*.8-.4],1).astype(np.float32);X0=np.stack([W/2+r.normal(0,235,N),H/2+r.normal(0,84,N)],1).astype(np.float32)
    f=ImageFont.truetype('hank.ttf',400);f.set_variation_by_axes([420]);t='Pratham Pednekar';d=ImageDraw.Draw(Image.new('L',(1,1)));f=ImageFont.truetype('hank.ttf',int(400*1040/d.textlength(t,font=f)*4));f.set_variation_by_axes([420])
    im=Image.new('L',(W*4,H*4));dr=ImageDraw.Draw(im);bb=dr.textbbox((0,0),t,font=f);dr.text((W*2-(bb[0]+bb[2])/2,H*2-(bb[1]+bb[3])/2-8),t,font=f,fill=255);ys,xs=np.nonzero(np.asarray(im)>127);j=r.choice(len(xs),N)
    Bn=np.stack([xs[j]/4+r.random(N)/4,ys[j]/4+r.random(N)/4],1).astype(np.float32);a,b,c=order(X0),order(S),order(Bn);S,X0,Bn=S[b],X0[a]+r.normal(0,16,X0.shape).astype(np.float32),Bn[c]
    ix=np.clip(S[:,0]+.5,0,W-1).astype(int),np.clip(S[:,1]+.5,0,H-1).astype(int);M=30000;D=np.stack([W/2+r.normal(0,300,M),H/2+r.normal(0,104,M)],1).astype(np.float32)
    # one long streamline per dust grain, looked up by phase
    fs=lambda x,y:np.sin(1.05*x)*np.cos(1.5*y)+.55*np.sin(2.1*y+.8*x)+.30*np.cos(2.3*x-1.2*y);path=[D.copy()];h=.01
    for _ in range(40):
        x,y=D[:,0]/190,(D[:,1]-H/2)/105;D=D+np.stack([(fs(x,y+h)-fs(x,y-h))/(2*h)*58,-(fs(x+h,y)-fs(x-h,y))/(2*h)*20],1).astype(np.float32)*.05;path.append(D.copy())
    np.savez('gr.npz',S=S,A=X0,B=Bn,arr=arr[ix[1],ix[0]],rel=rel[ix[1],ix[0]],u=r.random((N,4)).astype(np.float32),sx=ix[0],sy=ix[1],path=np.stack(path),dp=r.random(M).astype(np.float32),mask=cv2.GaussianBlur(np.asarray(im.resize((W,H),3)).astype(np.float32)/255,(0,0),20),marr=arr,mrel=rel,pa=A[ix[1],ix[0]]>.5)
Z=None;FB=faceband()
def get():
    global Z
    if Z is None:
        q=np.load('gr.npz');Z={k:q[k] for k in q};sc=np.load('scene.npy',mmap_mode='r');Z['sc']=sc
        c0=np.asarray(sc[int((4.9-S0)*FPS)]);Z['c0']=c0[Z['sy'],Z['sx']].astype(np.float32)/255;fi=np.clip((Z['rel']-S0)*FPS,0,len(sc)-1).astype(int);c1=np.zeros((N,3),np.float32)
        for k in np.unique(fi):m=fi==k;c1[m]=np.asarray(sc[k])[Z['sy'][m],Z['sx'][m]]/255.
        Z['c1']=c1;Z['cS']=curl(Z['S'],.5);r=Z['u'];ang=r[:,0]*6.283;dx=(Z['S'][:,0]-640)/640;Z['v']=np.stack([dx*70+np.cos(ang)*26+18,-34-46*r[:,1]+np.sin(ang)*22],1)*np.where(Z['pa'],.62,1.)[:,None];Z['v']=Z['v'].astype(np.float32)
        Z['cA']=curl(Z['A'],.5);Z['cB']=curl(Z['B'],.8);Z['tg']=np.maximum(11.75+1.0*Z['B'][:,0]/W+.5*r[:,2],Z['rel']+.12);Z['tn']=19.15+.22*(1-Z['B'][:,0]/W)+.2*r[:,2]
    return Z
def pos(z,t):
    """Position, flight phase and colour weights of every grain at time t."""
    u=z['u'];w=2*np.pi/T;k1,k2=np.floor(4+u[:,0]*4),np.floor(3+u[:,1]*4);tt=t%T
    nz=z['A']+np.stack([np.sin(w*k1*t+u[:,2]*6.283),np.cos(w*k2*t+u[:,3]*6.283)],1)*6.5
    if tt<9.2:
        dur=1.75+.35*u[:,3];s=(tt-(z['arr']-dur))/dur;e=sm(s)[:,None];sw=np.clip(np.sin(np.pi*e),0,1)**1.15;pre=(ss(.2,2.2,tt)*(1-e[:,0]))[:,None]
        P=nz+z['cA']*pre*16;P=P*(1-e)+z['S']*e;P=P+(z['cA']*46+z['cS']*24)*sw;return P,e[:,0],np.zeros(N),np.zeros(N)
    if tt<19.1:
        a=np.maximum(tt-z['rel'],0)[:,None];g=1-np.exp(-1.15*a);U=z['S']+z['v']*g/1.15*1.9+z['cS']*(30*(1-np.exp(-.8*a))*np.minimum(a*2,1));e=sm((tt-z['tg'])/2.55)[:,None];sw=np.clip(np.sin(np.pi*e),0,1)**1.15
        P=U*(1-e)+z['B']*e;P=P+(curl(P,.5)*58+curl(P*1.9+300,1.1)*17)*sw if (sw>1e-3).any() else P;return P,np.ones(N),a[:,0],e[:,0]
    s=(tt-z['tn'])/1.9;e=sm(s)[:,None];sw=np.clip(np.sin(np.pi*e),0,1)**1.1;P=z['B']*(1-e)+nz*e+(z['cB']*40+z['cA']*20)*sw;return P,np.zeros(N),np.zeros(N),1-e[:,0]
def splat(acc,P,w):
    i=np.floor(P[:,0]).astype(np.int32);j=np.floor(P[:,1]).astype(np.int32);o=(i>=0)&(i<W-1)&(j>=0)&(j<H-1)&(w[:,0]>1e-4);i,j,w=i[o],j[o],w[o];fx,fy=P[o,0]-i,P[o,1]-j;q=j*W+i
    for d,a in((0,(1-fx)*(1-fy)),(1,fx*(1-fy)),(W,(1-fx)*fy),(W+1,fx*fy)):
        for c in range(w.shape[1]):acc[c]+=np.bincount(q+d,a*w[:,c],W*H)
def render(k):
    z=get();t=k/FPS;out=np.broadcast_to(BG,(H,W,3)).astype(np.float32).copy();cov=np.zeros((H,W),np.float32)
    if t>=S0 and t<S1:
        cov=ss(z['marr']-.12-.10*FB,z['marr']+.42+.28*FB,t)*(1-ss(z['mrel']-.06,z['mrel']+.26+.34*FB,t))
        if cov.max()>0:
            q=np.asarray(z['sc'][min(int(round((t-S0)*FPS)),len(z['sc'])-1)]).astype(np.float32)/255;out=out*(1-cov[...,None])+q*cov[...,None]
    if cov.min()>.999:return (out*255+.5).astype(np.uint8)
    rest=np.array([240,243,247],np.float32)/255;l=np.array([86,150,255],np.float32)/255;r_=np.array([255,150,104],np.float32)/255;acc=np.zeros((5,W*H));n=9;cs=cov[z['sy'],z['sx']]
    for q in range(n):
        tt=t-.20*q/n
        if tt<0:tt+=T
        P,land,age,nm=pos(z,tt);t2=tt%T;g=(1-q/n)*2/n
        if t2<9.2:
            m=land[:,None]**1.4;col=rest*.86*(1-m)+(z['c0']*1.25+.04)*m;wt=.50+1.5*land**2;vis=1-cs;mv=np.sin(np.pi*land)*.45;air=mv
        elif t2<19.1:
            h=(1-np.exp(-(age*.62)**1.6))[:,None]*.92;w0=z['c1'];hot=w0*(1.1+.95*np.minimum(age*3,1)[:,None])+np.array([.075,.05,.055]);hot=hot/np.maximum(hot.max(1,keepdims=True),1);col=hot*(1-h)+rest*np.array([.82,.88,1.0])*.92*h;col=col*(1-nm[:,None])+rest*nm[:,None]
            wt=(1.05+.95*np.exp(-age*.9))*(1-nm)+nm*1.05;vis=1-cs;vis=vis*(age>0);mv=np.sin(np.pi*nm);air=mv
        else:
            col=np.broadcast_to(rest,(N,3))*(.86+.14*nm[:,None]);wt=.50+.55*nm;vis=np.ones(N);mv=np.sin(np.pi*nm);air=mv
        sx=1/(1+np.exp(-(P[:,0]/W-.5)*7))[:,None];tint=l*(1-sx)+r_*sx;mv=np.clip(mv*1.1,0,1)[:,None]*.80;col=col*(1-mv)+tint*mv;w=(wt*vis*g)[:,None];splat(acc,P,np.concatenate([w,w*col,w*air[:,None]],1))
    acc=acc.reshape(5,H,W).astype(np.float32);w=acc[0];c=acc[1:4].transpose(1,2,0)/(w[...,None]+1e-5);hold=ss(14.2,16.0,t)*(1-ss(19.1,20.1,t));al=(1-np.exp(-w*(.66+.55*hold)))
    A=load()['A'][...,0];al=al*(1-.72*A*cov)                 # grains stay behind whatever is still solid
    # residual dust: always the same slow streamlines, hidden while the scene is on
    dw=np.zeros(W*H);M=len(z['dp'])
    for q in range(6):
        f=(z['dp']+(t-.5*q/6)/T*2)%1;i=np.minimum((f*39.99).astype(int),39);fr=(f*40-i)[:,None];P=z['path'][i,np.arange(M)]*(1-fr)+z['path'][i+1,np.arange(M)]*fr;a=[dw];splat(a,P,(np.sin(np.pi*f)**2*(1-q/6)*2/6*1.5)[:,None])
    dw=dw.reshape(H,W).astype(np.float32);ed=ss(0,130,np.minimum(xx,W-1-xx))*ss(0,80,np.minimum(yy,H-1-yy));sup=1-ss(2.2,3.6,t)*(1-ss(12.6,14.8,t));dm=1-.94*np.clip(z['mask']*2.6,0,1)*hold
    ad=((1-np.exp(-dw*(.50+.35*hold)))*ed*sup*dm)[...,None];out=out*(1-ad)+np.array([112,136,178],np.float32)/255*ad
    c=c/np.maximum(c.max(2,keepdims=True),1);out=out*(1-al[...,None])+c*al[...,None];gl=cv2.GaussianBlur((acc[4]/(w+1e-5)*al)[...,None]*c,(0,0),9);out=out+gl*.22
    return (np.clip(out,0,1)*255+.5).astype(np.uint8)
def scene8(t):return (tone(scene(t))*255+.5).astype(np.uint8)
def bulk(fn,args,name,p):
    from numpy.lib.format import open_memmap
    m=None
    with Pool(p) as pool:
        for i,f in enumerate(pool.imap(fn,args,chunksize=2)):
            if m is None:m=open_memmap(name,'w+',np.uint8,(len(args),)+f.shape)
            m[i]=f
if __name__=='__main__':
    c=sys.argv[1];t0=time.time()
    if c=='setup':setup()
    if c=='scene':bulk(scene8,[S0+k/FPS for k in range(int((S1-S0)*FPS)+1)],'scene.npy',5)
    if c=='test':
        ks=[int(float(a)*FPS) for a in sys.argv[2:]]
        with Pool(4) as p:r=[f[...,::-1] for f in p.map(render,ks,chunksize=1)]
        r+=[r[0]*0]*(len(r)%2);cv2.imwrite('gt.png',np.vstack([np.hstack(r[i:i+2]) for i in range(0,len(r),2)]))
    if c=='all':bulk(render,list(range(NF)),'film.npy',5)
    if c=='part':
        a,b=int(sys.argv[2]),int(sys.argv[3]);m=np.load('film.npy',mmap_mode='r+')
        with Pool(5) as pool:
            for i,f in enumerate(pool.imap(render,range(a,b),chunksize=2)):m[a+i]=f
        m.flush()
    print(c,round(time.time()-t0),'s')
