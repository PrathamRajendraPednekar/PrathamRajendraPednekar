"""3D hot-gas simulation (advection, buoyancy, vorticity confinement, spectral pressure solve), ray-marched with self-shadowing and fire-lit smoke."""
import torch,numpy as np,sys,time,cv2
import torch.nn.functional as Fn
seed=int(sys.argv[1]);NT=int(sys.argv[2]);torch.set_num_threads(int(sys.argv[3]));torch.set_grad_enabled(False);torch.set_flush_denormal(True);K_=int(sys.argv[3])*2
def gs(F,P,mode_ac):
    'grid_sample is parallel only over batches: cut the lookup into slabs'
    sh=P.shape[:-1];p=P.reshape(-1,3);n=p.shape[0];m=-(-n//K_)
    if m*K_!=n:p=torch.cat([p,p[-1:].expand(m*K_-n,3)])
    o=Fn.grid_sample(F[None].expand(K_,*F.shape),p.view(K_,1,1,m,3),mode='bilinear',padding_mode='border',align_corners=mode_ac);return o[:,:,0,0].permute(1,0,2).reshape(F.shape[0],-1)[:,:n].reshape(F.shape[0],*sh)
def ext(a,f):
    for d in (1,2,3):a=f(a,f(torch.roll(a,1,d),torch.roll(a,-1,d)))
    return a
CFG={0:dict(n=(76,162,176),r=18,b=[(0,0,0),(10,-30,.95),(24,26,.9),(52,-12,.9),(78,30,.8)],wind=.10,burn=1.15),
     1:dict(n=(76,162,176),r=20,b=[(0,0,0),(16,24,.85),(34,-26,.8),(62,10,.9)],wind=-.06,burn=1.0),
     2:dict(n=(60,96,240),r=12,b=[(0,-44,0),(6,36,.95),(15,-6,.9),(24,74,.9),(32,-84,.9),(56,14,.9),(74,-50,.85)],wind=.05,burn=1.3)}[seed]
D,H,W=CFG['n'];g=torch.Generator().manual_seed(seed+5);N=(D,H,W)
z,y,x=torch.meshgrid(*[torch.arange(k,dtype=torch.float32) for k in N],indexing='ij');G=torch.stack([x,y,z],-1);S=torch.tensor([2/(W-1),2/(H-1),2/(D-1)])
k=torch.stack(torch.meshgrid(torch.fft.fftfreq(D),torch.fft.fftfreq(H),torch.fft.rfftfreq(W),indexing='ij'))*2*np.pi
kz,ky,kx=torch.sin(k);k2=2*(3-torch.cos(k).sum(0));k2[0,0,0]=1
def samp(F,P):return gs(F,P*S-1,True)
def noise(n,b,o=4):
    f=torch.fft.rfftn(torch.randn(n,n,n,generator=g));q=torch.sqrt(torch.fft.fftfreq(n)[:,None,None]**2+torch.fft.fftfreq(n)[None,:,None]**2+torch.fft.rfftfreq(n)[None,None]**2)*n
    a=torch.fft.irfftn(f*torch.where(q>1.5,q.clamp(min=1)**-b,0*q)*torch.exp(-(q/24)**2),s=(n,n,n));return a/a.std()
NZ=noise(64,1.9);NV=torch.stack([noise(64,2.2) for _ in range(3)])
def tex(P,f,F=NZ):                                                 # tiling lookup
    q=torch.remainder(P*f,64.);q=q/64*2-1;return gs(F if F.dim()==4 else F[None],q,False)
V=torch.zeros(3,*N);Q=torch.zeros(2,*N);X=G.permute(3,0,1,2).clone()     # Q: heat, smoke;  X: material coordinates for detail
sponge=(1-((y-(H-26))/26).clamp(0,1)*.35);gy=6
def project(V,div):
    f=torch.fft.rfftn(V,dim=(1,2,3));d=torch.fft.rfftn(div);r=(1j*(kx*f[0]+ky*f[1]+kz*f[2])-d)/k2
    return torch.fft.irfftn(torch.stack([f[0]+1j*kx*r,f[1]+1j*ky*r,f[2]+1j*kz*r]),s=N,dim=(1,2,3))
def step(t):
    global V,Q,X
    back=G-V.permute(1,2,3,0);mid=G-.5*(V+samp(V,back)).permute(1,2,3,0)
    A=samp(torch.cat([V,Q,X-G.permute(3,0,1,2)]),mid);V=A[:3];q1=A[3:5]
    q0=samp(q1,G+V.permute(1,2,3,0));cor=q1+.5*(Q-q0);mx=ext(Q,torch.maximum);mn=ext(Q,torch.minimum)
    mx=samp(mx,mid);mn=samp(mn,mid);Q=torch.minimum(torch.maximum(cor,mn),mx);X=A[5:]+G.permute(3,0,1,2)-0
    X=X-.012*(X-G.permute(3,0,1,2))
    div=torch.zeros(N)
    for i,(t0,dx,am) in enumerate(CFG['b']):
        a=t-t0;am=am or 1.
        if 0<=a<9:
            wob=(1+.24*tex(G+i*17,.55)[0]).clamp(.62,1.6);rr=torch.sqrt((x-W/2-dx)**2+((y-gy-3)*1.05)**2+(z-D/2-(i%3-1)*7)**2)/(CFG['r']*am*(.55+.09*a))*wob
            m=torch.exp(-rr**4);e=np.exp(-a/4.);div+=m*.55*e*am;Q[0]=torch.maximum(Q[0],m*(1.25 if a<6 else .9));Q[1]+=m*.10
            V[1]+=m*.55*e;V[0]+=m*e*.5*(x-W/2-dx)/CFG['r']
        if a>=4:                                                     # ground keeps burning in patches
            l=.62+.5*torch.sin(torch.tensor(a*.23+i*2.1));fl=torch.exp(-((x-W/2-dx-3*np.sin(a*.05+i))/(CFG['r']*.95))**2-((y-gy)/3.4)**2-((z-D/2-(i%3-1)*7)/(D*.12))**2)
            n=(tex(G+torch.tensor([i*9.,-t*1.7,0]),.8)[0]*.5+.5).clamp(0,1);Q[0]=torch.maximum(Q[0],fl*n*1.25*CFG['burn']*l.clamp(min=.25)*np.exp(-a/150));Q[1]+=fl*n*.035
    T=Q[0].clamp(min=0);burn=(.020+.050*(1-T).clamp(0,1))*T.clamp(max=1);Q[0]=(T-burn).clamp(min=0);Q[1]=(Q[1]+burn*1.15)*.9955
    V[1]+=T*.150+Q[1].clamp(max=1.2)*.010;V[0]+=CFG['wind']*.012*(y/H)*3
    V+=tex(G+torch.tensor([0,-t*.6,t*.4]),.42,NV)*(.05+.10*T)*(Q[1]>.02)
    w=torch.stack([torch.roll(V[2],-1,1)-torch.roll(V[2],1,1)-torch.roll(V[1],-1,0)+torch.roll(V[1],1,0),
                   torch.roll(V[0],-1,0)-torch.roll(V[0],1,0)-torch.roll(V[2],-1,2)+torch.roll(V[2],1,2),
                   torch.roll(V[1],-1,2)-torch.roll(V[1],1,2)-torch.roll(V[0],-1,1)+torch.roll(V[0],1,1)])*.5
    nr=lambda a:torch.sqrt(a[0]*a[0]+a[1]*a[1]+a[2]*a[2]);m=nr(w);n=torch.stack([torch.roll(m,-1,2)-torch.roll(m,1,2),torch.roll(m,-1,1)-torch.roll(m,1,1),torch.roll(m,-1,0)-torch.roll(m,1,0)]);n/=nr(n)+1e-4
    V+=.30*torch.stack([n[1]*w[2]-n[2]*w[1],n[2]*w[0]-n[0]*w[2],n[0]*w[1]-n[1]*w[0]]);V*=.992;V*=sponge;V[1]*=(y>gy-3);Q*=sponge**.3
    side=torch.minimum(x,W-1-x).clamp(max=10)/10;V*=side;V=project(V,div)
U=1.9;RH,RW=int(H*U),int(W*U);ry,rx=torch.meshgrid((torch.arange(RH)+.5)/U-.5,(torch.arange(RW)+.5)/U-.5,indexing='ij');ST=1.5
def render(t):
    F=torch.cat([Q,X-G.permute(3,0,1,2)]);s=Q[1].clamp(min=0);sh=lambda a,d:torch.cumsum(a,d)
    left=sh(s,2);top=torch.flip(sh(torch.flip(s,[1]),1),[1]);front=sh(s,0);tau=.55*left/2+.55*top/2+.25*front
    e=(Q[0]-.25).clamp(min=0)**1.5;lo=Fn.avg_pool3d(e[None],8,8);gl=lo;gl=Fn.avg_pool3d(Fn.pad(lo[None],(2,)*6,mode='replicate')[0],5,1);gl=.55*gl+.45*Fn.avg_pool3d(Fn.pad(lo[None],(1,)*6,mode='replicate')[0],3,1)
    gl=Fn.interpolate(gl[None],N,mode='trilinear')[0];F=torch.cat([F,tau[None],gl]);C=torch.zeros(3,RH,RW);E=torch.zeros(RH,RW);Tr=torch.ones(RH,RW)
    sun=torch.tensor([1.0,.80,.60])[:,None,None];sky=torch.tensor([.30,.34,.42])[:,None,None];fl=torch.tensor([1.,.40,.12])[:,None,None];alb=torch.tensor([.60,.51,.45])[:,None,None]
    for iz in np.arange(2,D-2,ST):
        P=torch.stack([rx,ry,torch.full_like(rx,iz)],-1)[None];a=samp(F,P)[:,0]
        if a[1].max()<.01 and a[0].max()<.05:continue
        mp=(P[0]+a[2:5].permute(1,2,0));n1=tex(mp[None],.95)[0,0];n2=tex(mp[None]+31,2.3)[0,0];b=(1-n1.abs()*.9)*.62+(1-n2.abs()*.9)*.38  # billows
        s=(a[1]*1.5-(.62-.62*b)*.9*(1-.45*(a[1]).clamp(0,1))).clamp(min=0);T=(a[0]+(b-.55)*.34*(a[0]>.12)).clamp(min=0)
        L=torch.exp(-a[5]*.12*(1.12-.3*b));dn=s*.30*ST
        em=((T-.34)/.62).clamp(0,1.2);ef=em**1.6;fc=torch.stack([ef*2.1+em*.35,ef**1.55*1.25+em*.05,ef**3*.52])
        ab=dn+em*.34*ST;al=1-torch.exp(-ab);c=alb*(sun*L*1.75+sky*(.36+.35*torch.exp(-a[5]*.05))+fl*(a[6]*9).clamp(max=2.6))*(.62+.5*b)
        C+=Tr*(al*c+fc*(1-torch.exp(-em*.62*ST)));E+=Tr*em;Tr=Tr*(1-al)
    o=torch.cat([C,(1-Tr)[None],E[None]*.12]).flip(1);return o.permute(1,2,0).numpy().astype(np.float16)
pick=[int(a) for a in sys.argv[4].split(',')] if len(sys.argv)>4 else None;out=[];t0=time.time()
for t in range(NT):
    step(t)
    if pick is None or t in pick:out.append(render(t))
print(seed,out[0].shape,'%.2fs/step'%((time.time()-t0)/NT),float(V.abs().max()),flush=True)
if pick:
    bg=cv2.resize(cv2.imread('plate_raw.png')[180:400,0:400,::-1].astype(np.float32)/255,(out[0].shape[1],out[0].shape[0]))
    r=[np.clip(bg*(1-o[...,3:4])+o[...,:3],0,None) for o in out];r=[1-np.exp(-1.0*a) if False else np.clip(a,0,1) for a in r];cv2.imwrite(f'fx{seed}.png',(np.hstack(r)[...,::-1]*255).astype(np.uint8))
else:np.save(f'fx{seed}.npy',np.stack(out))
