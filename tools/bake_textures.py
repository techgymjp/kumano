"""タイル可能なテクスチャと葉のアトラスを生成する。 python3 tools/bake_textures.py"""
import numpy as np, math, os
from PIL import Image, ImageDraw, ImageFilter
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter, map_coordinates
O=os.path.join(os.path.dirname(__file__),'..','assets','tex'); R=np.random.default_rng(7); N=512
def spec(n=N,beta=1.8,ax=1,ay=1,lo=1):
    fx=np.fft.fftfreq(n)*n; X,Y=np.meshgrid(fx*ax,fx*ay); f=np.hypot(X,Y); f[f<lo]=np.inf
    a=np.fft.ifft2(np.fft.fft2(R.standard_normal((n,n)))/f**beta).real
    a=(a-a.mean())/a.std(); return a
def n01(a,k=2): return np.clip(a/(2*k)+.5,0,1)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def mix(a,b,t): t=t[...,None] if np.ndim(t)==2 else t; return np.asarray(a)*(1-t)+np.asarray(b)*t
def warp(a,dx,dy):
    n=len(a); y,x=np.mgrid[0:n,0:n]; return map_coordinates(a,[(y+dy)%n,(x+dx)%n],order=1,mode='wrap')
def voro(k,n=N,sx=1,sy=1,k2=3):
    p=R.random((k,2))*n; q=np.concatenate([p+[i*n,j*n] for i in(-1,0,1) for j in(-1,0,1)])*[sx,sy]
    y,x=np.mgrid[0:n,0:n]; d,i=cKDTree(q).query(np.c_[x.ravel()*sx,y.ravel()*sy],k=k2); return d.reshape(n,n,-1),(i%k).reshape(n,n,-1)
def save(name,a,q=82): Image.fromarray((np.clip(a,0,1)*255).astype('uint8')).save(f'{O}/{name}.webp',quality=q,method=6)
def C(h): return np.array([int(h[i:i+2],16)/255 for i in(0,2,4)])
def strokes(base,cnt,cols,l,w,ang=None,blur=0):
    im=Image.fromarray((np.clip(base,0,1)*255).astype('uint8')); d=ImageDraw.Draw(im)
    for _ in range(cnt):
        x,y=R.random(2)*N; a=R.random()*6.28 if ang is None else R.normal(*ang); L=l*R.uniform(.5,1.3)
        c=C(cols[R.integers(len(cols))])*R.uniform(.55,1.2); c=tuple(int(min(1,v)*255) for v in c); b=R.normal(0,.35)
        for ox in(-N,0,N):
            for oy in(-N,0,N):
                X,Y=x+ox,y+oy
                if -L<X<N+L and -L<Y<N+L:
                    m=(X+math.cos(a)*L/2,Y+math.sin(a)*L/2); d.line([(X,Y),m,(m[0]+math.cos(a+b)*L/2,m[1]+math.sin(a+b)*L/2)],fill=c,width=w)
    return np.asarray(im)/255.
def shade(h,s): return np.clip(1+(h-np.roll(np.roll(h,3,0),2,1))*s,.45,1.5)
# 杉の樹皮
w=spec(beta=1.6)*5; a=warp(spec(beta=1.25,ax=.22,ay=3.2),w,0); b=warp(spec(beta=.9,ax=.3,ay=5),w,0)
crack=ss(.35,1.5,a+.45*b); c=mix(C('5e4636'),C('9a8674'),n01(b)); c=mix(c,C('74604f'),n01(spec(beta=2)))
c=mix(c,C('1d120d'),crack*.9)*shade(gaussian_filter(-a,1),.25)[...,None]
lich=ss(1.1,1.7,spec(beta=1.3))*(1-crack); c=mix(c,C('b3bfae'),lich*.55); save('bark',c)
# 石(花崗岩+地衣類+苔)
def stone(mossy,name,base='77786f'):
    f=spec(beta=1.1); g=spec(beta=.45); big=spec(beta=2)
    c=mix(C('4c4e4a'),C('a3a297'),n01(f*.8+big*.5)); c=mix(c,C(base),.35)
    c=c*(1+.13*g[...,None]); d,_=voro(40); cr=1-ss(0,2.2,(d[...,1]-d[...,0])); cr*=ss(-.2,.8,spec(beta=2))
    c=mix(c,C('25261f'),cr*.6); c=mix(c,C('c9d2c6'),ss(1.2,1.6,spec(beta=1.2))*.7)
    m=ss(mossy,mossy+.9,spec(beta=1.5)+.25*g); mg=mix(C('2e3f12'),C('7c8f2c'),n01(spec(beta=.7))); c=mix(c,mg,m*.92)
    save(name,c*shade(f,.12)[...,None])
stone(.4,'stone')
# 岩壁(縦の割れ目)
w=spec(beta=1.7)*13; d,i=voro(120,sx=1,sy=.38); tone=R.random(120)[i[...,0]]; e=warp(d[...,1]-d[...,0],w,w); f=spec(beta=1.3,ax=.7,ay=1.6)
c=mix(C('5d5b57'),C('a19b90'),np.clip(warp(tone,w,w)*.6+n01(f)*.5,0,1)); c=mix(c,C('201f1c'),(1-ss(0,6,e))*.8*ss(-.6,1.1,spec(beta=1.8)))*(1+.1*spec(beta=.5)[...,None])
c=mix(c,C('4a5426'),ss(.7,1.6,spec(beta=1.6))*.6); c=mix(c,C('2c2926'),ss(.8,2,warp(spec(beta=1.4,ax=.4,ay=5),w,0))*.6); save('rock',c*shade(f,.2)[...,None])
# 地面
b=mix(C('2b1d13'),C('4c3522'),n01(spec(beta=1.3))); c=strokes(b,9000,['7b5232','936a43','5b3a22','a27a4e','44301f','6e4a30'],16,1); c=strokes(c,350,['8c6b48','6b7034','a5723a','59401f'],9,4); c=c*(1+.1*spec(beta=1.4)[...,None]); save('litter',c)
b=mix(C('665444'),C('9a8468'),n01(spec(beta=1.4))); d,i=voro(900); g=ss(5,2.5,d[...,0])*(R.random(900)[i[...,0]]>.55); c=mix(b,C('aaa294')*1.0,g*.7)
c=mix(c,C('43362a'),ss(5,7,d[...,0])*.25); c=strokes(c,1300,['8a6240','5e4229','a88458'],12,1)*(1+.1*spec(beta=.6)[...,None]); save('path',c)
b=mix(C('2a3a10'),C('566b1c'),n01(spec(beta=1.4))); d,i=voro(5000); b=b*(1.35-.09*np.clip(d[...,0],0,6))[...,None]; c=strokes(b,1800,['7e9430','97a540','3b4c14'],5,1); save('moss',c)
b=mix(C('2c3a14'),C('4c5a22'),n01(spec(beta=1.5))); c=strokes(b,15000,['6d8033','8b9a48','4d6224','a3a35c','395019'],17,1); save('grass',c)
# 樹冠(山の遠景、明度のみ)
d,i=voro(520); t=R.uniform(.55,1,520)[i[...,0]]; h=np.clip(1-d[...,0]/17,0,1); c=(h**.7)*t; c=c*shade(h,1.6)*(1+.12*spec(beta=.4)); c=np.repeat((.12+.88*c)[...,None],3,2); c[...,1]=t; c[...,2]=n01(spec(beta=1.8)); save('forest',c,88)
# ノイズ4種・水面法線
c=np.stack([n01(spec(beta=1.7),2.4),n01(spec(beta=1.2),2.4),n01(spec(beta=.8),2.4)],-1); save('noise',c,92)
h=gaussian_filter(sum(np.abs(spec(beta=1.9,lo=l))*-.6 for l in(3,5)),1.2,mode='wrap'); gx=np.roll(h,-1,1)-np.roll(h,1,1); gy=np.roll(h,-1,0)-np.roll(h,1,0); k=5; z=np.ones_like(h); l=np.sqrt((gx*k)**2+(gy*k)**2+1)
save('water',np.stack([gx*k/l,gy*k/l,z/l],-1)*.5+.5,92)
# ---- 葉のアトラス 4x2 (各512, 2倍で描画し縮小) ----
S=1024
def cell(): return Image.new('RGBA',(S,S),(0,0,0,0))
def col(h,v=1): return tuple(int(min(1,x*v)*255) for x in C(h))+(255,)
def leaf(d,x,y,a,L,W,c,vein=True):
    pts=[]; 
    for t in np.linspace(0,1,9): pts.append((t,math.sin(t**.8*math.pi)*W/2))
    P=[(x+math.cos(a)*L*t-math.sin(a)*o,y+math.sin(a)*L*t+math.cos(a)*o) for t,o in pts]+[(x+math.cos(a)*L*t+math.sin(a)*o,y+math.sin(a)*L*t-math.cos(a)*o) for t,o in pts[::-1]]
    d.polygon(P,fill=c)
    if vein:
        k=tuple(int(v*.8) for v in c[:3])+(255,); d.line([(x,y),(x+math.cos(a)*L*.95,y+math.sin(a)*L*.95)],fill=k,width=max(1,int(W/12)))
def twig(d,x,y,a,L,w,depth,f):
    n=6; 
    for i in range(n):
        x2=x+math.cos(a)*L/n; y2=y+math.sin(a)*L/n; d.line([(x,y),(x2,y2)],fill=col('5b4633'),width=max(2,int(w*(1-i/n*.5)))); x,y=x2,y2; a+=R.normal(0,.14)
        if depth>0 and i>0:
            for s in(-1,1):
                if R.random()<.8: twig(d,x,y,a+s*R.uniform(.5,1.05),L*R.uniform(.4,.6),w*.6,depth-1,f)
        if depth<=1: f(d,x,y,a)
def blob(): # 不規則な輪郭。中にも穴をあけて葉のかたまりに見せる
    k=[(R.uniform(.03,.13),R.random()*6.28) for _ in range(6)]; h=[(R.uniform(170,850),R.uniform(150,860),R.uniform(28,70)) for _ in range(9)]
    def ok(x,y):
        a=math.atan2(y-500,x-512); r=math.hypot(x-512,y-500)/(400*(1+sum(m*math.sin((i+2)*a+p) for i,(m,p) in enumerate(k)))); return r<1 and R.random()>r**5*.8 and not any(math.hypot(x-u,y-v)<w for u,v,w in h)
    return ok
def broad():
    im=cell(); d=ImageDraw.Draw(im); ok=blob()
    def f(d,x,y,a):
        for _ in range(2):
            if ok(x,y): leaf(d,x,y,a+R.uniform(-1.5,1.5),R.uniform(56,92),R.uniform(26,40),col('ffffff',R.uniform(.42,1)))
    for a in(-1.57,-2.05,-1.1,-2.6,-.54): twig(d,512,1000,a,R.uniform(600,690)*(1 if abs(a+1.57)<.8 else .75),10,2,f)
    return im
def cedar():
    im=cell(); d=ImageDraw.Draw(im)
    def fr(x,y,a,L,w):
        n=int(L/7)
        for i in range(n):
            t=i/n; x+=math.cos(a)*9; y+=math.sin(a)*9; a+=R.normal(0,.03)+(.012 if math.cos(a)>0 else -.012)
            for s in(-1,1):
                b=a+s*R.uniform(.45,.8); l=w*(1-t*.6)*R.uniform(.7,1.2); d.line([(x,y),(x+math.cos(b)*l,y+math.sin(b)*l)],fill=col('ffffff',R.uniform(.4,1)),width=6)
    for k in range(38):
        t=k/38; x=512+R.normal(0,16); y=990-t*860; s=1 if k%2 else -1; d.line([(512,1000),(512,150)],fill=col('6b4f38'),width=8); fr(x,y,-1.57+s*R.uniform(.75,1.25),(1-t*.55)*R.uniform(360,480),62)
    fr(512,260,-1.57,200,60); return im
def fern():
    im=cell(); d=ImageDraw.Draw(im)
    for a0 in(-1.57,-2.15,-1.0,-2.65,-.5):
        x,y,a=512,1005,a0; L=R.uniform(800,930); n=34
        for i in range(n):
            t=i/n; x+=math.cos(a)*L/n; y+=math.sin(a)*L/n; a+=(.028 if a0>-1.5 else -.028 if a0<-1.6 else 0)
            w=150*math.sin(min(1,(t*1.15+.12))*math.pi)**.8 if t<.86 else 20
            for s in(-1,1): leaf(d,x,y,a+s*1.15,w*R.uniform(.9,1.1),20,col('ffffff',R.uniform(.55,1)),False)
            d.ellipse([x-3,y-3,x+3,y+3],fill=col('c8c090'))
    return im
def grass():
    im=cell(); d=ImageDraw.Draw(im)
    for _ in range(120):
        x=R.uniform(180,844); y=1020; a=-1.57+(x-512)/900+R.normal(0,.16); L=R.uniform(380,900); b=R.normal(0,.05)+(x-512)/9000; w=R.uniform(9,18); c=col('ffffff',R.uniform(.45,1)); q=14
        l,r=[],[]
        for i in range(q+1):
            ww=w*(1-i/q); l.append((x-ww/2,y)); r.append((x+ww/2,y)); x+=math.cos(a)*L/q; y+=math.sin(a)*L/q; a+=b
        d.polygon(l+r[::-1],fill=c)
    return im
def blossom():
    im=cell(); d=ImageDraw.Draw(im); ok=blob()
    def fl(d,x,y,a):
        if not ok(x,y): return
        for _ in range(2):
            X,Y=x+R.normal(0,26),y+R.normal(0,26); r=R.uniform(12,19); o=R.random()*6; v=R.uniform(.74,1)
            for k in range(5):
                q=o+k*1.257; px,py=X+math.cos(q)*r*.75,Y+math.sin(q)*r*.75; d.ellipse([px-r*.62,py-r*.62,px+r*.62,py+r*.62],fill=(int(255*v),int(228*v),int(236*v),255))
            d.ellipse([X-3,Y-3,X+3,Y+3],fill=(205,95,125,255))
    for a in(-1.57,-2.05,-1.1,-2.6,-.54): twig(d,512,1000,a,R.uniform(600,690)*(1 if abs(a+1.57)<.8 else .75),9,2,fl)
    return im
def flowers():
    im=cell(); d=ImageDraw.Draw(im)
    for _ in range(420):
        x=R.normal(512,190); y=1010-abs(R.normal(0,230))*(1-abs(x-512)/900); leaf(d,x,y,R.uniform(-2.6,-.5),40,9,col('4d6a26',R.uniform(.6,1.2)),False)
    for _ in range(520):
        x=R.normal(512,185); y=985-abs(R.normal(0,250))*(1-abs(x-512)/800); r=R.uniform(11,17); o=R.random()*6; v=R.uniform(.8,1)
        for k in range(5): q=o+k*1.257; px,py=x+math.cos(q)*r,y+math.sin(q)*r; d.ellipse([px-r*.6,py-r*.6,px+r*.6,py+r*.6],fill=(int(255*v),int(255*v),int(255*v),255))
        d.ellipse([x-4,y-4,x+4,y+4],fill=(150,60,110,255))
    return im
def pine():
    im=cell(); d=ImageDraw.Draw(im)
    def f(d,x,y,a):
        for _ in range(26):
            b=a+R.uniform(-1.4,1.4); l=R.uniform(50,90); d.line([(x,y),(x+math.cos(b)*l,y+math.sin(b)*l)],fill=col('ffffff',R.uniform(.4,1)),width=4)
    for a in(-1.57,-2.3,-.85,-2.8,-.34): twig(d,512,1000,a,R.uniform(520,680),14,1,f)
    return im
def suge():
    im=cell(); d=ImageDraw.Draw(im) # すすき
    for _ in range(44):
        x=R.uniform(380,644); y=1020; a=-1.57+(x-512)/420+R.normal(0,.08); L=R.uniform(600,980); b=(x-512)/8000; pts=[(x,y)]
        for i in range(16): x+=math.cos(a)*L/16; y+=math.sin(a)*L/16; a+=b; pts.append((x,y))
        d.line(pts,fill=col('b9a86c',R.uniform(.6,1)),width=5)
        if R.random()<.6:
            for i in range(60):
                p=pts[-1-R.integers(0,5)]; c=a+R.normal(0,.4); d.line([p,(p[0]+math.cos(c)*46,p[1]+math.sin(c)*46)],fill=col('efe6cf',R.uniform(.75,1)),width=2)
    return im
A=np.zeros((1024,2048,4))
for k,f in enumerate([broad,cedar,fern,grass,blossom,flowers,pine,suge]):
    a=np.asarray(f().resize((512,512),Image.LANCZOS))/255.; 
    # 透明部の色を葉の色で埋める(縁の黒ずみ防止)
    rgb,al=a[...,:3],a[...,3:]; s=rgb*al; w=al.copy(); fill=np.zeros_like(rgb); 
    for sg in(1,3,9,30,120):
        g=gaussian_filter(s,(sg,sg,0)); gw=gaussian_filter(w,(sg,sg,0)); m=(fill.sum(-1,keepdims=True)==0)&(gw>1e-3); fill=np.where(m,g/np.maximum(gw,1e-6),fill)
    a=np.concatenate([np.where(al>.6,rgb,fill),al],-1); a[:3]=a[-1:]=a[-1:]*0+0; a[:, :3,3]=0; a[:,-3:,3]=0
    y,x=divmod(k,4); A[y*512:y*512+512,x*512:x*512+512]=a
Image.fromarray((A*255).astype('uint8')).save(f'{O}/leaves.webp',quality=80,method=6,exact=True)
