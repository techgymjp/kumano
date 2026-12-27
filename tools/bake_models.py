"""猿・熊・人・八咫烏をSDFから立体化し、頂点色とボーンの重みを付けて出力する。 python3 tools/bake_models.py
形式: u32 頂点数,u32 索引数, f32 pos*3, i8 nrm*4, u8 rgba*4(a=毛の長さ), u8 bone*4, u8 weight*4, u16 index"""
import numpy as np, os, struct, sys
from concurrent.futures import ProcessPoolExecutor
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter
O=os.path.join(os.path.dirname(__file__),'..','assets','mdl')
def C(h): return np.array([int(h[i:i+2],16)/255 for i in(0,2,4)])
def ell(P,c,r,rot=0):
    q=P-np.array(c); 
    if rot: s,k=np.sin(rot),np.cos(rot); q=np.stack([q[...,0],q[...,1]*k-q[...,2]*s,q[...,1]*s+q[...,2]*k],-1)
    r=np.array(r); a=np.linalg.norm(q/r,axis=-1); b=np.linalg.norm(q/r**2,axis=-1); return a*(a-1)/np.maximum(b,1e-6)
def cap(P,a,b,ra,rb):
    a,b=np.array(a),np.array(b); ab=b-a; t=np.clip(((P-a)@ab)/(ab@ab),0,1); return np.linalg.norm(P-(a+t[...,None]*ab),axis=-1)-(ra+(rb-ra)*t)
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
K=1.; SFX='' # 軽量版は格子を粗くする
def low(f,*a):
    global K,SFX
    K,SFX=1.62,'_l'; return f(*a)
def bake(name,prims,lo,hi,vox,color,sm=.03,bones=True):
    """prims: (bone, fn, 接合の丸み)"""
    vox=vox*K; name+=SFX
    ax=[np.arange(l,h,vox) for l,h in zip(lo,hi)]; P=np.stack(np.meshgrid(*ax,indexing='ij'),-1)
    d=None
    for b,f,k in prims: v=f(P); d=v if d is None else smin(d,v,k)
    V,F,_,_=marching_cubes(d.astype('f4'),0,spacing=(vox,)*3); V=V+np.array(lo); F=F[:,::-1]
    A,B,Cc=V[F[:,0]],V[F[:,1]],V[F[:,2]]; fn=np.cross(B-A,Cc-A); N=np.zeros_like(V)
    for i in range(3): np.add.at(N,F[:,i],fn)
    N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
    g=np.stack(np.gradient(d),-1); idx=tuple(np.clip(np.round((V-np.array(lo))/vox).astype(int),0,np.array(d.shape)-1).T)
    if (N*g[idx]).sum()<0: N=-N; F=F[:,::-1]
    nb=max(p[0] for p in prims)+1; D=np.full((len(V),nb),9.); 
    for b,f,k in prims: D[:,b]=np.minimum(D[:,b],f(V))
    W=np.exp(-np.maximum(D-D.min(1,keepdims=True),0)/sm); o=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,o,1)
    if o.shape[1]<4: o=np.pad(o,((0,0),(0,4-o.shape[1]))); w=np.pad(w,((0,0),(0,4-w.shape[1])))
    w=w/w.sum(1,keepdims=True); wi=np.round(w*255).astype(int); wi[:,0]+=255-wi.sum(1)
    col=np.clip(color(V,N),0,1); assert len(V)<65536,(name,len(V))
    with open(f'{O}/{name}.bin','wb') as f:
        f.write(struct.pack('<II',len(V),F.size)); f.write(V.astype('<f4').tobytes()); f.write((np.pad(N,((0,0),(0,1)))*127).astype('i1').tobytes())
        f.write((col*255).astype('u1').tobytes()); f.write(o.astype('u1').tobytes()); f.write(wi.astype('u1').tobytes()); f.write(F.astype('<u2').tobytes())
    return f'{name} verts {len(V)} tris {len(F)}'
def near(V,c,r,s=.02): return np.clip((r-np.linalg.norm((V-np.array(c)),axis=1))/s+.5,0,1)[:,None]
def ellm(V,c,r,s=.25): return np.clip((1-np.linalg.norm((V-np.array(c))/np.array(r),axis=1))/s+.5,0,1)[:,None]
L=lambda f,*a,**k:(lambda P:f(P,*a,**k))
# ボーン: 0腰 1胸 2頭 3/4上腕 5/6前腕 7/8腿 9/10脛 11尾   前方=+z
def monkey():
    p=[(0,L(ell,(0,.50,-.22),(.15,.155,.19)),.05),(0,L(ell,(0,.51,-.05),(.142,.15,.22)),.08),(1,L(ell,(0,.545,.13),(.15,.165,.19)),.08),(1,L(cap,(0,.60,.2),(0,.72,.33),.105,.085),.06),
       (2,L(ell,(0,.79,.37),(.118,.122,.125)),.05),(2,L(ell,(0,.745,.462),(.052,.045,.058)),.035),(2,L(ell,(0,.825,.455),(.082,.02,.03)),.03),(11,L(cap,(0,.58,-.37),(0,.63,-.47),.042,.024),.03)]
    for s in(-1,1):
        i=0 if s<0 else 1
        p+=[(2,L(ell,(s*.117,.79,.37),(.018,.038,.032)),.012),(3+i,L(cap,(s*.12,.53,.18),(s*.135,.30,.13),.075,.05),.05),(5+i,L(cap,(s*.135,.30,.13),(s*.13,.055,.19),.047,.03),.03),(5+i,L(ell,(s*.13,.024,.225),(.035,.022,.06)),.025),
            (7+i,L(cap,(s*.105,.47,-.24),(s*.135,.29,-.13),.1,.066),.05),(9+i,L(cap,(s*.135,.29,-.13),(s*.13,.07,-.27),.055,.032),.03),(9+i,L(ell,(s*.13,.026,-.215),(.036,.024,.085)),.025),(2,L(ell,(s*.043,.798,.478),(.0145,.0135,.012)),.004)]
    def col(V,N):
        n=np.sin(V[:,0]*61)*np.sin(V[:,1]*47)*np.sin(V[:,2]*53); base=C('8d7a62')*(1+.12*n[:,None]); belly=C('c3b49b')
        c=base+(belly-base)*np.clip(-N[:,1:2]*.9,0,1); c=c+(C('6d5c49')-c)*np.clip(N[:,1:2],0,1)*.35; fur=np.full((len(V),1),1.)
        def on(c,fur,m,h,f): return c+(C(h)-c)*m,fur+(f-fur)*m
        face=ellm(V,(0,.775,.50),(.078,.078,.062)); c,fur=on(c,fur,face,'d0705f',0)
        c,fur=on(c,fur,ellm(V,(0,.727,.515),(.034,.007,.03),.6),'8a3a36',0)
        for s in(-1,1):
            c,fur=on(c,fur,near(V,(s*.043,.798,.486),.0185,.004),'c98a3a',0); c,fur=on(c,fur,near(V,(s*.043,.799,.492),.0095,.003),'0c0806',0); c,fur=on(c,fur,near(V,(s*.013,.757,.518),.006,.004),'5d2824',0)
            c,fur=on(c,fur,ellm(V,(s*.128,.79,.375),(.02,.036,.03)),'c67a68',.1); c,fur=on(c,fur,ellm(V,(s*.13,.015,.235),(.05,.042,.075)),'9a5f52',.05); c,fur=on(c,fur,ellm(V,(s*.13,.012,-.2),(.05,.042,.11)),'9a5f52',.05)
            c,fur=on(c,fur,ellm(V,(s*.05,.49,-.415),(.056,.075,.05)),'cf5d55',0)
        return np.concatenate([c,fur],1)
    return bake('monkey',p,(-.28,-.02,-.55),(.28,1.0,.6),.0125,col,.018)
def bear():
    p=[(0,L(ell,(0,.70,-.45),(.29,.31,.38)),.1),(0,L(ell,(0,.70,-.08),(.29,.31,.45)),.12),(1,L(ell,(0,.76,.34),(.29,.33,.36)),.12),(1,L(cap,(0,.80,.5),(0,.84,.78),.22,.17),.1),
       (2,L(ell,(0,.86,.88),(.165,.16,.18)),.07),(2,L(cap,(0,.80,.98),(0,.775,1.14),.085,.062),.06),(2,L(ell,(0,.795,1.195),(.036,.03,.025)),.015),(11,L(ell,(0,.78,-.83),(.06,.05,.07)),.05)]
    for s in(-1,1):
        i=0 if s<0 else 1
        p+=[(2,L(ell,(s*.145,1.0,.85),(.06,.065,.03)),.03),(3+i,L(cap,(s*.2,.70,.38),(s*.21,.38,.34),.15,.105),.08),(5+i,L(cap,(s*.21,.38,.34),(s*.2,.10,.40),.1,.08),.05),(5+i,L(ell,(s*.2,.055,.47),(.085,.055,.13)),.05),
            (7+i,L(cap,(s*.19,.62,-.5),(s*.21,.36,-.40),.19,.125),.09),(9+i,L(cap,(s*.21,.36,-.40),(s*.2,.11,-.56),.11,.08),.05),(9+i,L(ell,(s*.2,.055,-.47),(.085,.055,.14)),.05),(2,L(ell,(s*.072,.90,1.03),(.016,.016,.014)),.004)]
        for k in range(4): p.append((5+i,L(cap,(s*.2+(k-1.5)*.038,.05,.585),(s*.2+(k-1.5)*.038,.015,.64),.012,.004),.006))
    def col(V,N):
        n=np.sin(V[:,0]*31)*np.sin(V[:,1]*27)*np.sin(V[:,2]*23); c=C('1b1613')*(1+.2*n[:,None]); fur=np.ones((len(V),1))
        def on(c,fur,m,h,f): return c+(C(h)-c)*m,fur+(f-fur)*m
        c,fur=on(c,fur,ellm(V,(0,.775,1.12),(.1,.085,.15)),'8b6a4c',.15); c,fur=on(c,fur,ellm(V,(0,.8,1.2),(.045,.036,.04)),'0a0808',0); c,fur=on(c,fur,ellm(V,(0,.735,1.15),(.05,.01,.1),.6),'2a0f0d',0)
        x=np.abs(V[:,0]); arc=np.abs(V[:,1]-(.50+.9*x)); m=np.clip((.045-arc)/.02,0,1)*np.clip((.2-x)/.03,0,1)*(V[:,2]>.35)*np.clip((V[:,2]-V[:,1]+.0)*8,0,1); c,fur=on(c,fur,m[:,None],'efe6d2',1)
        for s in(-1,1):
            c,fur=on(c,fur,near(V,(s*.072,.90,1.042),.02,.006),'120a06',0)
            for k in range(4): c,fur=on(c,fur,ellm(V,(s*.2+(k-1.5)*.038,.03,.625),(.014,.03,.03)),'cfc6b4',0)
        return np.concatenate([c,fur],1)
    return bake('bear',p,(-.55,-.04,-1.0),(.55,1.2,1.35),.029,col,.04)
def human(name,kind):
    robe=kind!='hiker'; p=[(0,L(ell,(0,1.18,0),(.2,.26,.125)),.06),(0,L(ell,(0,.95,0),(.17,.17,.12)),.08),(0,L(cap,(0,1.38,0),(0,1.5,.01),.055,.05),.04),(0,L(ell,(0,1.60,.015),(.085,.115,.1)),.02)]
    for s in(-1,1):
        w=.09 if robe else .055; p+=[(0,L(cap,(s*.19,1.35,0),(s*.29,1.1,.02),.07,w),.05),(0,L(cap,(s*.29,1.1,.02),(s*.2,.98,.22),w,w*1.15 if robe else .04),.04),(0,L(ell,(s*.17,.97,.26),(.035,.045,.045)),.01),
           (0,L(cap,(s*.09,.85,0),(s*.1,.45,.0),.115 if robe else .085,.085 if robe else .06),.05),(0,L(cap,(s*.1,.45,0),(s*.1,.08,-.01),.062,.045),.03),(0,L(ell,(s*.1,.04,.05),(.048,.04,.12)),.02)]
    if kind=='pilgrim': p+=[(0,L(cap,(0,.95,0),(0,.32,0),.17,.27),.08),(0,L(ell,(0,1.72,0),(.31,.045,.31)),.01),(0,L(ell,(0,1.77,0),(.1,.07,.1)),.04)]
    if kind=='hiker': p+=[(0,L(ell,(0,1.22,-.2),(.17,.25,.12)),.02),(0,L(ell,(0,1.66,.0),(.098,.08,.108)),.01)]
    if kind=='yamabushi': p+=[(0,L(ell,(0,.98,-.16),(.17,.15,.09)),.02),(0,L(ell,(0,1.71,.075),(.035,.032,.035)),.008)]+[(0,L(ell,(x,y,z),(.045,.045,.045)),.006) for x,y,z in((-.08,1.27,-.13),(.08,1.27,-.13),(-.1,1.2,.14),(.1,1.2,.14))]
    if kind=='torch': p+=[(0,L(ell,(0,1.61,0),(.105,.135,.115)),.02)]
    pal=dict(yamabushi=('ece6d6','7a6040','e9e3d4'),pilgrim=('b93a3a','c9524a','f0ece0'),hiker=('2456b0','20242c','1b1d22'),torch=('efece4','efece4','efece4'))[kind]
    def col(V,N):
        c=np.repeat(C(pal[0])[None],len(V),0); y=V[:,1:2]; low=np.clip((.93-y)/.02,0,1); c=c+(C(pal[1])-c)*low; c=c+(C(pal[2])-c)*np.clip((.42-y)/.02,0,1)
        c=c+(C('4a3a2c' if robe else '3a3330')-c)*np.clip((.1-y)/.02,0,1)
        def on(m,h):
            nonlocal c; c=c+(C(h)-c)*m
        on(ellm(V,(0,1.59,.03),(.1,.14,.12)),'d5a585'); on(ellm(V,(0,1.68,-.035),(.12,.12,.115)),'17120f')
        for s in(-1,1): on(ellm(V,(s*.17,.97,.27),(.05,.055,.06)),'d5a585')
        if kind=='pilgrim': on(np.clip((y-1.675)/.01,0,1),'c9a868'); on(((np.linalg.norm(V[:,[0,2]],axis=1)>.13)&(V[:,1]>1.66))[:,None]*1.,'c9a868')
        if kind=='hiker': on(ellm(V,(0,1.22,-.25),(.18,.26,.13)),'1c2a4c'); on(np.clip((y-1.64)/.01,0,1),'20242c')
        if kind=='torch': on(((V[:,1]>1.45)&(V[:,2]<.075))[:,None]*1.,'efece4'); on((np.abs(V[:,1]-1.0)<.035)[:,None]*1.,'b99b62')
        if kind=='yamabushi':
            on(ellm(V,(0,1.71,.09),(.045,.04,.04)),'0c0a09'); on(ellm(V,(0,.98,-.19),(.18,.16,.1)),'b9a47c')
            for x,yy,z in((-.08,1.27,-.13),(.08,1.27,-.13),(-.1,1.2,.14),(.1,1.2,.14)): on(near(V,(x,yy,z),.055,.012),'d8881e' if x<0 else '3f7a3a')
        return np.concatenate([c*(.94+.06*np.sin(V[:,0:1]*90)*np.sin(V[:,1:2]*7)),np.zeros((len(V),1))],1)
    return bake(name,p,(-.42,-.03,-.42),(.42,1.95,.42),.026,col)
def crow():
    p=[(0,L(ell,(0,0,0),(.13,.12,.3)),.05),(0,L(ell,(0,.09,.31),(.085,.085,.1)),.06),(0,L(cap,(0,.08,.39),(0,.045,.53),.032,.007),.02),(0,L(ell,(0,.0,-.38),(.1,.018,.2)),.06)]
    for x in(-.07,0,.07): p+=[(0,L(cap,(x,-.08,-.02),(x,-.27,.03),.016,.012),.02),(0,L(cap,(x,-.27,.0),(x,-.275,.1),.011,.006),.01)]
    def col(V,N): return np.concatenate([np.repeat(C('12131c')[None],len(V),0)+np.clip(N[:,1:2],0,1)*C('10142a'),np.zeros((len(V),1))],1)
    return bake('crow',p,(-.2,-.32,-.65),(.2,.24,.6),.019,col)
if __name__=='__main__':
    with ProcessPoolExecutor(4) as x:
        fs=[x.submit(monkey),x.submit(bear),x.submit(crow)]+[x.submit(human,k,k) for k in('yamabushi','pilgrim','hiker','torch')]+[x.submit(low,monkey),x.submit(low,bear),x.submit(low,crow)]+[x.submit(low,human,k,k) for k in('yamabushi','pilgrim','hiker','torch')]
        for f in fs: print(f.result())
